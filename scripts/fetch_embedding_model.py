"""Download the pinned GGUF files used by document search (Chat C3 and C3.1).

- Qwen3-Embedding-0.6B Q8_0, the official Qwen GGUF (C3).
- Qwen3-Reranker-0.6B Q8_0, converted by ggml-org, the llama.cpp maintainers (C3.1).

Run explicitly; nothing in OakGPT downloads weights implicitly:

    python scripts/fetch_embedding_model.py [--dest models]

Each file is fetched from a fixed repository revision, streamed to ``<name>.part`` and
renamed only after its SHA-256 matches the value published for that revision.
Only GET requests are made; nothing is uploaded.
"""

import argparse
import hashlib
import sys
from pathlib import Path
from urllib.request import Request, urlopen

# File name: (repository, revision, size in bytes, SHA-256 published for that revision).
FILES = {
    "Qwen3-Embedding-0.6B-Q8_0.gguf": (
        "Qwen/Qwen3-Embedding-0.6B-GGUF",
        "370f27d7550e0def9b39c1f16d3fbaa13aa67728",
        639150592,
        "06507c7b42688469c4e7298b0a1e16deff06caf291cf0a5b278c308249c3e439",
    ),
    "qwen3-reranker-0.6b-q8_0.gguf": (
        "ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF",
        "a02f48bb4f057028298c21fa033da2b30d7742d5",
        639153184,
        "22c9979ce4fbcdc5acdc310c6641c32797eff1aa980b8f7a2db8a8ea23429a48",
    ),
}
CHUNK = 1 << 20


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def fetch(name: str, repository: str, revision: str, size: int, expected: str, dest: Path) -> None:
    target = dest / name
    if target.is_file() and target.stat().st_size == size and sha256_of(target) == expected:
        print(f"ok (already present): {target}")
        return
    url = f"https://huggingface.co/{repository}/resolve/{revision}/{name}"
    partial = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    received = 0
    request = Request(url, headers={"User-Agent": "oakgpt-fetch"})
    with urlopen(request, timeout=60) as response, partial.open("wb") as stream:
        while block := response.read(CHUNK):
            stream.write(block)
            digest.update(block)
            received += len(block)
            if received % (64 * CHUNK) < CHUNK:
                print(f"  {name}: {received / size:6.1%}", flush=True)
    if received != size or digest.hexdigest() != expected:
        partial.unlink()
        raise RuntimeError(f"{name}: size or SHA-256 mismatch; file discarded")
    partial.replace(target)
    print(f"ok: {target} sha256={expected}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", type=Path, default=Path("models"))
    parser.add_argument(
        "--only", choices=("embedding", "reranker"), help="fetch one model instead of both"
    )
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=True)
    for name, (repository, revision, size, expected) in FILES.items():
        if args.only is None or args.only in name.lower():
            fetch(name, repository, revision, size, expected, args.dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
