# AgentShield-PQ — Agent instructions

## Start each session

- Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) and [PROGRESS.md](PROGRESS.md) before implementation. They preserve the dissertation decisions, architecture, researcher preferences, experiment design, evidence history and current next step.
- Work from the Git root `~/Desktop/BITS/Dissertation`. The application PoC is in `agentshield-pq/`. Inspect Git status, actual source, dependencies and relevant logs; preserve existing user changes.
- Distinguish confirmed choices, observed results, proposed designs and unresolved historical details. The [original dissertation conversation](https://chatgpt.com/share/6b292ab3-a2ac-83ec-9336-507d726f21d9) is a primary source.

## Research guardrails

- Project F is core: a context-aware Agentic RAG security gateway using fine-tuned pretrained transformers, independent deterministic authorization and post-quantum signed permits verified before execution.
- Project I (signed document provenance) and quantum machine learning are optional. PQC is core. Preserve these boundaries unless the researcher changes scope.
- Demonstrate a Cybersecurity Operations AI Assistant in a synthetic enterprise environment. Retain E1–E6 AI security comparisons, the planned pretrained/fine-tuned DeBERTa versus Qwen prompt-based classifier comparison (PROJECT_CONTEXT.md §8.1.1), and unsigned, ECDSA P-256 and ML-DSA-44 cryptographic comparisons.
- Favor incremental reproducible work on the Apple M4 Mac, public or synthetic datasets, pretrained model fine-tuning, a real-time working prototype, and rigorous comparative analysis. Discuss material changes in scope, architecture or evaluation with the researcher.
- Keep the working title and research objectives in PROJECT_CONTEXT.md. Formal approval, exact deadlines and detailed historical PoC instructions remain open. Use [PROJECT_CONTEXT.md §7.1–7.4](PROJECT_CONTEXT.md#71-owasp-risk-mapping-for-the-dissertation) for OWASP mappings, use cases, threat assumptions, milestone problem statements and viva preparation.

## Researcher-led implementation and viva preparation

The researcher requested hands-on learning starting after the first autonomous PoC implementation milestones. Use the current walkthrough numbering in PROJECT_CONTEXT.md §7.4 and the learning checkpoint in PROGRESS.md.

- Begin each milestone with the problem being solved, why it matters in an enterprise setting, relevant threat and OWASP risk (or technical feasibility objective), expected technical outcome and its relationship to the dissertation.
- Explain concepts and design choices incrementally. Provide one manageable hands-on step at a time with the specific working directory, source file, commands/code, expected outputs, and rationale.
- The researcher creates/edits files and runs implementation and experiment commands. Wait for their reported results, answer questions, and interpret the evidence before progressing. Execute development tasks autonomously only when explicitly requested by the researcher.
- Distinguish actual implemented/tested behavior, user-reported hands-on outcomes, proposed production use cases and unverified assumptions. If a step has limitations or fails, explain the significance and record it.
- For ML milestones, first walk through the dataset task, semantic ground-truth labels and example pairs; then explain split integrity, input serialization, trainable parameters, training/evaluation and measured limitations before asking the researcher to rerun training.
- Record the problem, threat model, control, evidence, residual limitation and viva explanation for each meaningful step or milestone in PROGRESS.md. Maintain durable problem/OWASP/control mapping in PROJECT_CONTEXT.md §7.1–7.4. Use official versioned OWASP references and avoid claims of complete risk elimination or compliance.

## Implementation and security

- Treat model output, retrieved content and proposed tool arguments as untrusted. Independently validate schema, principal, task scope and authorization. Isolate the trusted signer; verify permits, freshness and replay state before execution. Fail closed on security errors.
- Use maintained cryptographic providers and retain ML-DSA-44 for the PoC. Keep test private keys, credentials, tokens and sensitive incident data out of commits and logs. Use synthetic fixtures and mock side effects.
- Reuse the existing Python agent and crypto fixtures where appropriate. Retain qwen3.5:9b with thinking disabled unless a justified comparison warrants changing models. Check installed dependencies before adding new ones.
- Make small, reviewable changes. Prefer explicit schema, policy and serialization boundaries; test rejected actions against observable state. Never claim formal benchmark performance from smoke tests.
- The PoC source, datasets and model artifacts are tracked; the versioned .gitignore excludes private.pem, the local virtual environment, local result logs, and generated caches. Never force-add a private key. The previously exposed standalone test key is retained locally for historical fixture reproduction only; generate fresh ephemeral signing keys for new demos. Verify staged filenames using `git diff --cached --name-status` when handling sensitive files. Do not commit or publish without the researcher's direction.

## Reproducibility

From the Git root:

```bash
git status --short --branch
agentshield-pq/.venv/bin/python --version
agentshield-pq/.venv/bin/python -m pip list
# Requires local Ollama and the selected model; runs three prompts.
agentshield-pq/.venv/bin/python agentshield-pq/poc/agent/test_agent.py
```

The agent runner now returns the Ollama message and retains its original three-prompt CLI when invoked directly. Run the verified integrated PoC and regression suite from the Git root:

```bash
# Offline model snapshot, automatically selects MPS or CPU.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 agentshield-pq/.venv/bin/python -B agentshield-pq/poc/classifier/classifier_smoke.py
# Local Ollama required; creates temporary test keys and synthetic in-memory tickets.
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/agent/authorized_demo.py
# Full gateway: offline cached classifier, synthetic RAG, local Ollama and temporary keys.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 agentshield-pq/.venv/bin/python -B agentshield-pq/poc/agent/gateway_demo.py
# Deterministic authorization and gateway regressions; no Ollama or ML runtime required.
agentshield-pq/.venv/bin/python -B -m unittest discover -s agentshield-pq/poc/agent -p 'test_*.py' -v
```

The gateway classifies the complete user input and each retrieved document before passing context to Ollama. Block flagged, malformed, overlength or failed classifier inputs. The demo uses a trusted synthetic principal and exact preselected ticket scope, permission-filtered lexical retrieval, independently checked affirmative task grammar and incident-evidence consistency, ML-DSA-44 signed permits, and a public-key-only verifier. Preserve fail-closed behavior and the attack tests. The live risk checks remain deterministic. The contextual transformer was fine-tuned and evaluated offline; its validation-selected threshold is a pilot setting and its held-out misses preclude using it as an authorization substitute. Preserve independent authorization and injection gates. Persistent replay state, real identity and process-separated services remain future work.

## Contextual action-risk training and evaluation

Run from the Git root using the existing virtual environment and cached model:

```bash
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/dataset.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/train_evaluate.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/predict_contextual.py
agentshield-pq/.venv/bin/python -B -m unittest discover -s agentshield-pq/poc/contextual_risk -p 'test_*.py' -v
```

Milestone 7's synthetic pilot and hands-on walkthrough are complete. Milestone 8 prioritizes reducing RISK false negatives while tracking false positives and legitimate task utility. Choose thresholds and checkpoints with an explicitly documented validation-only security/utility criterion; retain independent deterministic authorization, and report failure cases. The pilot test set has already informed error analysis, so use new untouched evaluation groups for subsequent research claims. Keep versioned datasets and artifacts, audit public dataset citation, license, provenance, label semantics, duplicates and possible overlap with model training data. Select public injection datasets and agent benchmarks alongside independently reviewed SOC contextual data; raw prompt-injection labels alone do not label authorized actions. Follow PROJECT_CONTEXT.md §8.3 and the Milestone 8 plan.

The dataset comprises synthetic incident-family-disjoint train/validation/test splits. Keep labels independent of existing detector output, exclude labels/reasons/split IDs from model input, and choose epochs/thresholds using validation only. Preserve selected weights, raw predictions, data hashes and metrics under `poc/contextual_risk/artifacts/`. The shipped safetensors contains only the trainable final block, pooler and classifier parameters; it must be loaded over the pinned local base revision. Never overwrite the cached original injection detector. The pilot evaluation compares identical preconstructed action/context records and is separate from live end-to-end gateway and formal E1–E6 experiments.

## Milestone 8 results and Milestone 9 shadow integration

The researcher completed the v2 contextual experiment (PROGRESS.md §20; PROJECT_CONTEXT.md §8.3.2). Preserve v1 and both v2 artifact directories, the 816-record datasets_v2 dataset, and evaluation_v2 predictions. The weighted v2 selected checkpoint improved test recall to 88.46% but missed nine risks and failed the 95% target. Existing gateway and OR-combined results are offline simulations. The learned contextual model is now integrated in observation-only shadow mode. Treat the now-inspected v2 holdout as diagnostic for future improvements. Separate deepset fine-tuning and fixed public evaluation are complete (PROGRESS.md §21, PROJECT_CONTEXT.md §8.3.3). Preserve original detector plus injection artifacts/weight_1 and weight_3 and evaluation/metrics.json. Validation-selected weighted threshold .35 attains 90% deepset recall and 62.83% NotInject FPR; standard threshold .09 attains 93.33% and 66.37%. Both fail the provisional 95% test recall and 30% hard-negative FPR criteria. M9 observation-only integration is complete (PROGRESS.md §22; PROJECT_CONTEXT.md §6.7); shadow errors/disagreements must not grant or deny operations. Use new held-out data for later optimization claims, since public test results have now been inspected. Do not merge injection labels into contextual authorization truth or claim test independence until model training overlap is considered. Keep raw public source provenance and audit license evidence before redistribution.

Researcher-run v2 reproduction commands (from agentshield-pq with .venv active):
```bash
python poc/contextual_risk/dataset_v2.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/contextual_risk/train_recall_utility.py --risk-weight 1
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/contextual_risk/train_recall_utility.py --risk-weight 3
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/contextual_risk/evaluate_v2.py
```

Separate injection reproduction (from agentshield-pq with .venv active):
```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/classifier/evaluate_injection_baseline.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/classifier/train_injection.py --injection-weight 1
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/classifier/train_injection.py --injection-weight 3
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/classifier/evaluate_injection_models.py
```

The reproduced evaluation uses already frozen configurations. Keep training and final evaluation separate in new experiments; apply the researcher-led workflow.

## Milestone 9 completion and Milestone 10 continuation

The native gateway optional ShadowCapture publishes reached-stage observations to a bounded queue; worker inference is separate from enforcement. Preserve the frozen weighted injection .35 and contextual .05 benchmarks and original active injection/authorization/ML-DSA checks. Native combined demo produced 6 scored observations/3 disagreements, zero reported drops or capture errors, authorized low executed and out-of-scope high blocked. Researcher verified 40/40 gateway/crypto and 8/8 contextual tests. Maintain this functional boundary. Queue/capture errors and discarded observation counts are diagnostic; no new authority. Shared-process worker and synchronous snapshot costs require separate measurement, and the test harness uses synthetic content and a stub agent. Keep shadow input content transient and only metadata/scores in local ignored logs.

From agentshield-pq with .venv active:
```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/agent/shadow_gateway_demo.py
python -B -m unittest discover -s poc/agent -p 'test_*.py' -v
python -B -m unittest discover -s poc/contextual_risk -p 'test_*.py' -v
```

Next researcher-led step is M10.1 freeze benchmark protocol and workloads under PROJECT_CONTEXT.md §8.1–8.2, including E1–E6 AI security configurations, pretrained/fine-tuned DeBERTa versus Qwen3.5:9b, and equivalent unsigned/ECDSA P-256/ML-DSA-44 permit comparisons. Measure attack success/legitimate completion and classifier risk metrics, repeated latency/size/resource evidence under comparable conditions; distinguish offline detection, decision simulation and actual execution. Preserve M9 demo and tests; new held-out evaluation for subsequent model optimization. M11 demo remains. Project F and PQC core; Project I and QML optional.

## Maintain project memory

After every meaningful development session:

- Update PROGRESS.md with date, goal, changed files, exact commands, actual test results (including failures/skips), evidence, decisions and rationale, blockers, and next smallest action with acceptance criteria. Preserve previous results and explicitly correct stale claims.
- Update PROJECT_CONTEXT.md when durable scope, architecture, research decisions, dependencies or experimental design change. Mark proposed versus confirmed details.
- Update AGENTS.md for changes to collaboration instructions, repository conventions and regular build/test commands.
- Cross-check all three files. Distinguish newly run tests from historical evidence and keep evidence traceable. Maintain README.md as the public-facing project overview with observed findings, current limitations and quick-start instructions; keep dissertation abstract revisions under docs/ABSTRACT.md.
