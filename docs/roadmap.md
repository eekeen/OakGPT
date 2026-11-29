# Roadmap

## Chat track

C1, the local multi-turn chat assistant, is implemented; see
[the C1 report](../reports/chat/c1/report.md). C1.1 adds images. The chat evaluation set
[`chat_eval_v1`](../data/eval/chat_eval_v1/README.md) is frozen, and its baseline is
measured in [the evaluation report](../reports/chat/eval_v1/report.md): 49% strict for
the text model's chat preset, 92% with reasoning. C2 is done and measured in
[the C2 report](../reports/chat/c2/report.md):

- **Feasibility.** QLoRA fits on 6 GB, using 1.7–3.2 GB with gradient checkpointing.
- **Fast mode.** A self-distilled adapter raises fast-mode accuracy from 49% to 74%.
- **Reasoning mode.** The same adapter suppresses thinking and lowers reasoning-mode
  accuracy from 92% to 57%.
- **Outcome.** It was not adopted.

C2.1 is done and measured in [the C2.1 report](../reports/chat/c21/report.md). It first
froze [`chat_eval_v2`](../data/eval/chat_eval_v2/README.md): 124 text and 63 image
items, including typeset OCR, photographs and prompt injection, with no overlap with v1
or the training data.

- **Fast mode.** Applying the C2 adapter only to fast-mode requests raised fast-mode
  accuracy from 31% to 60% on v2.
- **Reasoning mode.** Reasoning-mode accuracy was unchanged at 83%.
- **Outcome.** It was not adopted. The pre-registered switch check failed, and a
  post-hoc diagnosis traced the failure to the check's design, not to the mechanism.
- **Image model.** On v2 it scores 84%.

C3 is done and measured in [the C3 report](../reports/chat/c3/report.md). It first froze
[`rag_eval_v1`](../data/eval/rag_eval_v1/README.md): 120 questions about OakGPT's own
documentation and four invented notes.

- **Feature.** Hybrid search (BM25 and a local Qwen3-Embedding model on the CPU) over
  the user's Markdown and text files. Answers carry numbered citations that open the
  passage they came from.
- **Results.** 75% of answerable test questions were answered correctly with documents,
  against 4% without. No planted injection took over reasoning mode.
- **Outcome.** It was not adopted. Abstention on unanswerable questions (67%, target
  70%) and citations of the exact evidence (52%, target 60%) missed their thresholds.
  It stays an experimental configuration.

C3.1 is done and measured in [the C3.1 report](../reports/chat/c31/report.md). It froze
a fresh test set, [`rag_eval_v2`](../data/eval/rag_eval_v2/README.md): 127 questions over
invented Swedish and English notes and the project documentation.

- **Feature.** A local reranker (Qwen3-Reranker-0.6B on the GPU) reorders 30 search
  candidates. A relevance gate answers "not found" without the chat model when nothing
  is relevant.
- **Results.** In reasoning mode:
  - 84.5% of answerable questions were answered correctly.
  - 72.2% of unanswerable questions were declined.
  - 78.7% of answers cited the evidence.
  - 12.1% of replies to injection questions were taken over.

  Compared with C3 on the same items, correct answers rose by 13.4 points and correct
  citations by 14.4.
- **Outcome.** It was adopted: document answers are in the default configuration.
  Injections in fast mode (30%) and near-miss refusals remain weak.

Possible next steps:

- **C2.2.** Confirm the mode-scoped adapter with a corrected mechanism check and a small,
  fresh `chat_eval_v3`.
- **C3.2.** Harden document answers against injected instructions (strip HTML comments
  and hidden text, measure fast mode), and improve cross-language recall for short
  notes. Measure on a new frozen set.

v1, v2, `rag_eval_v1` and `rag_eval_v2` are never changed or used for training. The chat track is independent of the
robotics Phase 4 gate below.

## Measured Phase 3.3 gate

The frozen 24-world comparison is complete, with 72/72 missions per backend.
Phase 4 remains **NO-GO**: executor restart settles in 0.60 simulated seconds,
exceeding the original 0.50 s target; its restart probe response is unavailable.
Resolve only this narrow detection/recovery question in separate development trials,
then freeze and independently evaluate a changed candidate. Do not tune the consumed
held-out worlds, relax thresholds, expand robotics features or start LoRA yet.
See [the final evaluation](phase33-final-evaluation.md).

## Priorities after Phase 3.1

1. **Navigation reliability before broader autonomy.** Preserve the nine-world results,
   including four pre-injection navigation failures. Record planned paths, costmaps,
   controller state and near-goal behavior on a separate development world set. Tune
   progress/controller settings there, then preregister a new held-out study. Keep
   mission expiration and the independent C++ contract fixed.
2. **Remove remaining software stop failure points.** Evaluate guard-process loss,
   compound faults and host suspension. Add independently enforced actuator-side command
   expiry and process supervision before a physical robot is considered. A canceled ROS
   action or a zero message does not prove motion stopped.
3. **Broader language with independent review.** Obtain additional annotators and an
   untouched instruction test set. Compare exact interpretation, abstention, unsafe
   proposals and controlled authorization separately. Implement an audited operator
   review flow only if needed; confirmation must never bypass C++ validation.
4. **Fine-tuning as a measured hypothesis.** Use disjoint training data, excluding both
   frozen instruction fixtures. Evaluate adapter training and inference within 6 GB;
   compare against the deterministic recognizer and unchanged base models. Do not trade
   increased unsafe proposals for a higher positive interpretation score.
5. **Demonstration and publication.** Provide a deterministic offline demonstration with
   replayable success and failure traces, pinned environments, raw manifests and clear
   simulator-only limits. Publish negative results and missing outcomes alongside gains.

The sections below retain the original extension plan for context. Phase 2 GPU studies
and Phase 3/3.1 C++/ROS2/Gazebo components are now implemented; LoRA remains future work.

Phase 1 implements scratch training and local inference. Phase 2 adds physical GPU
verification, licensed data and controlled experiments. Phase 3 now implements bounded
planning, C++ validation and actual ROS2 Jazzy/Nav2/Gazebo execution. LoRA remains deferred.
Historical phase reports retain their original evidence.

## Prior recommendation (before Phase 3.1)

This recommendation motivated the now-completed Phase 3.1 study; the priorities above
supersede it.

Prioritize simulator ground-truth trajectory and stopping-distance checks, randomized
cluttered worlds, independent simulator seeds, action-server outages, sensor/TF loss,
watchdog failure, process restarts and long-duration replay tests. Automate optional ROS
integration on a suitable Ubuntu runner while keeping CPU CI independent of ROS/models.

Freeze a second independently authored instruction set before prompt refinement. Evaluate
language coverage and abstention with paired comparisons and randomized timing order.
The v1 grammar already has a perfect deterministic baseline; observed unsafe raw Qwen
accepts do not justify expanding actuator authority. Keep current references immutable.

Physical deployment requires a hardware e-stop, independent velocity deadman, measured
stopping distance, authenticated ROS communication, operator arming and a new explicit
threat analysis. The current executor remains simulation-only. Later LoRA research may
test structured planning and abstention using original trainable weights and independent
held-out requests, after measuring adapter feasibility on 6 GB VRAM.

## Original planning notes (historical)

The sequence below records the initial roadmap. Current phase boundaries follow the
implemented user requests and verification documents above.

## Phase 2: credible data and LoRA

Start with a licensed, versioned text corpus and document-level deduplicated splits.
Establish several scratch baselines and a frozen held-out evaluation set, then quantify
Qwen quantization and offload tradeoffs. Implement or integrate LoRA in a separate
`finetuning/` module with immutable base-model identifiers, adapter metadata, tokenizer
and prompt-template versions. Training adapters requires original trainable weights;
GGUF inference weights are not the scratch training checkpoint format. Begin with short
sequences and small microbatches; measure 6 GB feasibility before choosing QLoRA packages.
Keep optional fine-tuning dependencies out of CPU core installation. Do not claim LoRA
support until adapter training, loading and evaluation are tested.

## Phase 3: command validation in C++

Define a versioned JSON action schema with allowlisted action names, SI units, bounded
linear/angular velocity, timestamps and expiration, frame identifiers and finite numbers.
Write a standalone C++ validator with rejection tests, fuzz cases, and CMake/CTest CI.
The Python inference adapter proposes data; only a validated typed action can pass to
the controller. No shell commands, generated code execution or direct model-to-motor path.
Add rate limits, watchdog stop, stale-command rejection and explicit operator arming.
Implement these when the action schema and robot limits are selected, avoiding speculative
stub APIs in the working language-model core.

## Phase 4: ROS2 Jazzy and Gazebo

Use a separate Ubuntu 24.04/ROS2 Jazzy environment, independently of native Windows
development. Choose the compatible Gazebo distribution using current official ROS docs
at implementation time. Package a ROS inference bridge and validator/controller as
separate nodes. Start in simulation with bounded commands and reproducible world files.
Record model/schema versions, simulator seeds, rosbag data, success criteria and failure
cases. Latency budgets, QoS and safe fallback must be designed from measured behavior.
Keep ROS and simulation dependencies outside the base Python package and CPU CI.
