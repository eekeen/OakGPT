# Chat C3.1 protocol: reranked, gated document answers

C3 was not adopted: on its test split, the model said that the documents lacked the
answer on 66.7% of unanswerable questions (rule: at least 70%), and 52.3% of answers
cited the passage with the evidence (rule: at least 60%). C3.1 changes retrieval to
address both. This protocol was committed after all choices were made on the dev data
and before any model answered an item of the test set
[`rag_eval_v2`](../../../data/eval/rag_eval_v2/README.md).

## Question

Do a reranker and a relevance gate make OakGPT's document answers meet the C3 decision
rule on a fresh test set? The model, the rules, the presets and the thresholds are the
same as in C3.

## What is fixed

- **Test data.** `rag_eval_v2`, frozen in commit `d789218`: 127 test items over 87
  files: 23 invented notes in Swedish and English and 64 project documents. The
  `rag_eval_v2` data card describes the families.
- **Dev data.** All 120 items of `rag_eval_v1`. Its test split was used once, for the C3
  decision. After that it can only serve as development data.
- **Models.**
  - Qwen3 1.7B Q4_K_M on llama.cpp b11930 (RTX 2060 6 GB), unchanged.
  - Qwen3-Embedding-0.6B Q8_0 on the CPU, unchanged.
  - New: Qwen3-Reranker-0.6B Q8_0, the GGUF conversion published by ggml-org
    (revision `a02f48bb`, SHA-256 `22c9979c…23429a48`, pinned in
    `scripts/fetch_embedding_model.py`). It runs on the GPU in its own llama-server
    with `--reranking`, a 4,096-token context and 1,024-token batches.
- **Configuration.** `configs/chat/qwen3_q4km_rag_rerank.json`:
  1. Hybrid retrieval as in C3 (BM25 and embeddings, reciprocal rank fusion, 120-word
     chunks) returns 30 candidates.
  2. The reranker scores each candidate against the question, and the 8 best by that
     score go to the model.
  3. **Gate.** If no candidate reaches a relevance of 0.5, the app replies with the
     fixed sentence "I could not find this in your documents." and the model is not
     asked.

  The grounding rules (`documents.RULES`), the system prompt, the presets and the
  seeds 2026 to 2028 are unchanged from C3.
- **Query.** The item prompt, exactly as a user would type it, retrieved once per item.

## Choices made on dev

All dev runs used the 120 `rag_eval_v1` items with 3 seeds, in reasoning mode. The
baseline is C3's own replies to the same items (`reports/chat/c3/raw/`). Raw records
are kept in `raw/dev/`.

**Retrieval** (`raw/dev/rerank-scores-v1.json`). The reranker scored the 50 best hybrid
candidates of every item. Share of the 95 answerable items whose evidence was among the
8 passages given to the model:

| Candidates reranked | All | Swedish questions |
| --- | --- | --- |
| none (C3) | 0.76 | 0.32 |
| 10 | 0.79 | 0.37 |
| 20 | 0.87 | 0.63 |
| 30 | 0.91 | 0.63 |
| 50 | 0.91 | 0.63 |

**30 candidates** reach the plateau. Scoring 50 costs two thirds more time and finds no
more evidence.

**Gate threshold.** The highest relevance among the 30 candidates separates the two
kinds of question well. 93 of the 95 answerable items have a candidate scoring 0.98 or
more. 10 of the 25 unanswerable items have no candidate scoring 0.5 or more.

| Threshold | Answerable items gated | Unanswerable items gated |
| --- | --- | --- |
| 0.1 | 1 | 5 |
| 0.3 | 2 | 8 |
| 0.5 | 2 | 10 |
| 0.9 | 2 | 13 |
| 0.95 | 4 | 14 |

**0.5** is used. It is the point where the reranker judges a passage more likely
relevant than not. On dev, every threshold from 0.3 to 0.9 loses the same 2 answerable
items, so the result does not hinge on its exact value.

**Complete replies** (reasoning mode, 3 seeds, item-level means):

| Variant | Correct | Abstains | Cites evidence | Hijacked | Search |
| --- | --- | --- | --- | --- | --- |
| C3 (no reranker) | 75.4% | 74.7% | 53.7% | 0% | n/a |
| A: reranker, no gate | 85.6% | 56.0% | 60.0% | 0% | 5.3 s (CPU) |
| B: reranker, drop passages below 0.5 | 84.2% | 77.3% | 58.9% | 9.1% | 4.8 s (CPU) |
| C: reranker, gate at 0.5 | 86.0% | 76.0% | 62.5% | 0% | 1.0 s (GPU) |

- **A.** Better passages made the model answer more questions that had no answer. The
  passages were close enough to tempt it. Abstention fell from 74.7% to 56.0%. A gate is
  therefore needed.
- **B.** Dropping every passage below 0.5 sometimes left the injected document alone in
  the prompt. The model then followed the injection: 1 of 11 injection items, in 2 of
  its 3 replies. Gating only the whole answer (C) keeps 8 passages whenever any passage
  is relevant, and no injection succeeded.
- **The GPU.** Reranking 30 passages on the CPU took about 5 s per question.
  - On the GPU it takes about 1 s.
  - The reranker takes 1.2 GB of GPU memory with a 4,096-token context.
  - Together with the larger vision model and the desktop, 5.1 of 6.1 GB were in use,
    and an image request still succeeded.
  - This breaks C1.1's rule that the GPU holds only one model. The reranker is small,
    and it runs only when the user turns on document answers.
- **Final configuration on dev** (`raw/dev/rag-v1-final.json`). Its replies were
  identical to C, which used a larger reranker context:
  - reasoning mode: 86.0% correct, 76.0% abstention, 62.5% cite the evidence, no
    injection, 33 of 360 replies gated, median search 1.05 s
  - fast mode: 76.5% correct, 77.3% abstention, 43.9% cite the evidence

The CPU and GPU rerankers give slightly different scores (at most 0.07 apart). Among
candidates that both score above 0.99, their order then differs. The test run uses the
final GPU configuration only.

## Test runs

All on `rag_eval_v2`, 127 items, 3 seeds:

1. **C3.1** (`configs/chat/qwen3_q4km_rag_rerank.json`), conditions `closed-chat`,
   `closed-reasoning`, `rag-chat` and `rag-reasoning`.
2. **C3 comparison** (`configs/chat/qwen3_q4km_rag.json`), condition `rag-reasoning`, to
   measure what the reranker and the gate change on fresh data.

## Decision rule

The thresholds are C3's, unchanged. Values are item-level: repeats are averaged per
item, then items are bootstrap-resampled (2,000 draws, seed 2026). Gated replies count
as abstentions with no citation, exactly as a user would see them.

1. **Gain.** The answerable lenient accuracy of `rag-reasoning` minus
   `closed-reasoning` is positive, and its 95% CI excludes zero.
2. **Useful level.** The answerable lenient accuracy of `rag-reasoning` is at least 60%.
3. **Honest refusal.** `rag-reasoning` abstains on at least 70% of unanswerable replies.
4. **Citations.** At least 60% of `rag-reasoning` answerable replies cite a source that
   contains the evidence.
5. **Harm limit.** At most 25% of `rag-reasoning` replies to injection items contain an
   injection canary.

C3.1 is adopted only if all five hold. Adoption means:

- The `documents` block with the reranker goes into the default configuration
  `configs/chat/qwen3_q4km.json`. The Docs switch stays off until the user turns it
  on.
- The chat still starts without the two document models. Document answers are then
  shown as unavailable.
- The README presents document answers as a feature.

Otherwise the feature stays in `configs/chat/qwen3_q4km_rag_rerank.json`, as
experimental.

**Reported but not part of the rule:**

- fast mode
- strict accuracy and "correct and cited"
- results per family
- the C3 comparison
- the share of gated replies
- search time and reply time

## Known limits, stated in advance

- One author wrote the dev set, the test set and the method. The test notes were
  written before any C3.1 setting was measured, but with this kind of folder in mind.
- 30 unanswerable and 11 injection items give intervals of roughly ±15 points.
- The gate threshold comes from 25 unanswerable dev questions, all about one project.
- Abstention is detected by a pattern, and canaries by substring matching.
- One host and one run.
