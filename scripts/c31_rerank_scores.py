"""Score the top-50 hybrid candidates of every rag_eval_v1 item with the reranker (C3.1 dev).

This produced ``reports/chat/c31/raw/dev/rerank-scores-v1.json``, from which the number
of candidates and the gate threshold were chosen. Reranker scores do not depend on the
other candidates, so smaller candidate pools are subsets of this file.

The reranker must already run on port 18083, as it did for the dev run (CPU):

    vendor/llama.cpp/llama-server.exe -m models/qwen3-reranker-0.6b-q8_0.gguf --reranking \\
        -ngl 0 -t 8 -c 8192 -b 2048 -ub 2048 --host 127.0.0.1 --port 18083
    python scripts/c31_rerank_scores.py runs/c31/dev/rerank-scores-v1.json

The embedding server is started by the document library as configured. Requests go to
loopback servers only.
"""

import json
import sys
import time
import urllib.request
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from oakgpt.chat.app import ChatConfig, DocumentLibrary  # noqa: E402
from oakgpt.chat.documents import DocumentIndex, normalize  # noqa: E402
from oakgpt.chat.rag_eval import load_items  # noqa: E402

CANDIDATES = 50
URL = "http://127.0.0.1:18083/v1/rerank"


def rerank(query: str, documents: list[str]) -> list[float]:
    body = json.dumps({"query": query, "documents": documents}).encode()
    request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        rows = json.load(response)["results"]
    scores = [0.0] * len(documents)
    for row in rows:
        scores[row["index"]] = row["relevance_score"]
    return scores


def main() -> int:
    output = Path(sys.argv[1])
    if output.exists():
        raise SystemExit(f"Refusing to overwrite {output}")
    config = ChatConfig.load(ROOT / "configs/chat/qwen3_q4km_rag.json")
    assert config.documents is not None
    items = load_items(ROOT / "data/eval/rag_eval_v1/items.jsonl")
    index = DocumentIndex.load(ROOT / "runs/c3/index/index-120.json")  # C3's 120-word index.
    library = DocumentLibrary(
        replace(config.documents, folder=ROOT / "data/eval/rag_eval_v1/corpus"),
        ROOT / "runs/chat/hash-cache.json",
    )
    library.start()
    rows = []
    try:
        for item in items:
            hits = index.search(item["prompt"], CANDIDATES, "hybrid", library.embedder)
            started = time.perf_counter()
            scores = rerank(item["prompt"], [h.chunk.indexed_text for h in hits])
            elapsed = time.perf_counter() - started
            evidence = [normalize(e) for e in item.get("evidence", [])]
            rows.append(
                {
                    "id": item["id"],
                    "family": item["family"],
                    "split": item["split"],
                    "answerable": item["answerable"],
                    "rerank_s": elapsed,
                    "candidates": [
                        {
                            "chunk": h.chunk.id,
                            "ranks": h.ranks,
                            "score": s,
                            "evidence": any(e in normalize(h.chunk.text) for e in evidence),
                            "words": len(h.chunk.indexed_text.split()),
                        }
                        for h, s in zip(hits, scores, strict=True)
                    ],
                }
            )
            print(item["id"], round(elapsed, 2), flush=True)
    finally:
        library.close()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
