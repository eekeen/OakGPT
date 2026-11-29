# Fixture data and evaluation v1

`train.txt` and `validation.txt` are original OakGPT prose released under the repository
MIT license. They have separate content and are never concatenated before splitting.
Character vocabulary is fitted only to training text. Byte vocabulary covers UTF-8.
These corpora are pipeline fixtures, not a meaningful language training dataset.

`eval/chat_eval_v1/` is the frozen chat evaluation set (40 text and 27 synthetic image
items); its own [README](eval/chat_eval_v1/README.md) is the data card.

`eval/chat_eval_v2/` replaces v1 for decisions made after Chat C2. It holds 124 text and
63 image items, including typeset documents and 19 Wikimedia Commons photographs under
their own licences. Its text was checked to share no prompt or 8-gram with v1 or the C2
training data; see its [README](eval/chat_eval_v2/README.md).

`eval/rag_eval_v1/` is the Chat C3 document-answering set: 120 questions (30 dev, 90
test) over a 65-file corpus of OakGPT's own documentation at commit `02b9d7b` plus four
invented notes, two in Swedish and two with planted prompt injections. See its
[README](eval/rag_eval_v1/README.md).

`eval/rag_eval_v2/` is the Chat C3.1 test set: 127 test questions over 23 invented notes
in Swedish and English and a later snapshot (`1c2d5c4`) of the project documentation. It
includes version conflicts, four new injection styles and 30 near-miss questions with no
answer. See its [README](eval/rag_eval_v2/README.md).

`finetune/c2_distill_v1/` is the Chat C2 training data. It contains generated prompts,
contamination statistics, and the local model's reasoning-mode answers (`distilled/`).
`eval/c2_open_probe_v1/` holds 12 open-ended prompts used only to measure reply length.
Both are described in the [C2 protocol](../reports/chat/c2/protocol.md).

`eval/local_smoke_v1.jsonl` contains eight original, fixed, hand-authored prompts. Each
record defines a stable ID, prompt, accepted answers and scoring rule. It covers elementary
arithmetic, factual recall, copying, simple reading and classification. None of the
evaluation records are used as training examples. Do not tune against this test set.
It is deliberately small and has low statistical power. It is not a standardized
intelligence, safety, robotics, or general reasoning benchmark.

Exact-match normalization applies Unicode NFKC, case folding and whitespace collapse.
Contains scoring requires word boundaries around accepted phrases. Punctuation is not
removed; arithmetic answers requested as numbers must be exactly the accepted number.
Inspect raw responses: heuristic containment can pass an answer that also contradicts
itself. Version the dataset file if examples, references or scoring change.

For substantive experiments, add a documented, licensed text corpus with immutable
document-level train/validation/test splits, deduplicate before splitting, record hashes
and acquisition versions, and retain an untouched test set. A public benchmark should
include contamination caveats for pretrained models. Do not commit external large data.
