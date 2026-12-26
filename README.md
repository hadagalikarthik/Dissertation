# AgentShield-PQ

**Context-aware AI security gateway for agentic RAG applications using post-quantum cryptographic authorization.**

AgentShield-PQ is an M.Tech dissertation project exploring how AI agents can be prevented from exceeding authorized user intent when their inputs, retrieved documents or delegated actions are manipulated.

The prototype combines transformer-based security classifiers, permission-aware retrieval, contextual action-risk checks, independent authorization and ML-DSA-44 signed action permits. It uses a simulated Cybersecurity Operations (SOC) assistant to demonstrate legitimate and adversarial workflows.

**Status:** Proof of concept complete (Milestones 1–11). The live SOC demonstration, learned-model shadow integration, comparative security/model/cryptographic experiments and evidence verification are complete. Expanded dissertation research and formal evaluation follow.

[Research abstract](docs/ABSTRACT.md) · [Project context](PROJECT_CONTEXT.md) · [Progress and experiments](PROGRESS.md)

## The problem

Agentic retrieval-augmented generation (RAG) systems combine large language models (LLMs), retrieved external knowledge and tools that can perform operations on enterprise systems. Untrusted documents or prompts can redirect the behavior of an agent even when it has legitimate credentials.

AgentShield-PQ investigates three related security challenges:

- **Manipulated intent** — direct or indirect prompt injection changes an agent's behavior.
- **Unauthorized tool use** — a proposed action conflicts with the user's approved task, permissions or incident evidence.
- **Action integrity** — an approved request is modified, forged or replayed before execution.

The research emphasizes these risks from the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/).

| OWASP risk | Investigated control |
|---|---|
| [ASI01 — Agent Goal Hijack](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) | Prompt and document inspection, contextual action-risk checks |
| [ASI02 — Tool Misuse and Exploitation](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) | Independent, action-specific authorization and controlled execution |
| [ASI07 — Insecure Inter-Agent Communication](https://genai.owasp.org/agentic-applications-2026/asi07-insecure-inter-agent-communication/) | Signed action permits, integrity verification, expiry and replay protection |

The dissertation evaluates detection effectiveness, legitimate task completion, action integrity and security overhead against rule-based, pretrained, fine-tuned and classical cryptographic baselines.

Related risks, threat assumptions and coverage limitations are explained in [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md#71-owasp-risk-mapping-for-the-dissertation).

## Architecture

```mermaid
flowchart TD
    U[User request] --> I[Prompt injection detection]
    I -->|Safe| R[Permission-aware RAG retrieval]
    K[Synthetic SOC knowledge base] --> R
    R --> D[Retrieved document inspection]
    D -->|Safe| A[Local Qwen LLM agent]
    A -->|Informational response| O[Return response]
    A -->|Tool proposal| C[Contextual action-risk checks]
    C -->|Acceptable| P[Independent authorization]
    T[Trusted principal and task scope] --> R
    T --> P
    T --> V
    P -->|Approved| S[ML-DSA-44 signed action permit]
    S --> V[Executor-side signature, expiry and replay verification]
    V -->|Valid| E[Synthetic ticket execution]
    I -->|Injection or error| B[Block request]
    D -->|Injection or error| B
    C -->|Risk detected| B
    P -->|Denied| B
    V -->|Invalid| B
    I -.-> Q[Optional bounded shadow queue]
    D -.-> Q
    C -.-> Q
    Q -.-> M[Frozen fine-tuned classifiers]
    M -.-> L[Observation metadata and scores]
```

[View the original research architecture diagram](images/Architecture.png).

The agent proposes an operation. Independent policy validates the operation, a trusted signer binds the approved parameters to a permit, and the verifier checks the permit before creating a synthetic ticket. Permits use the Module-Lattice-Based Digital Signature Algorithm (ML-DSA), standardized in [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final).

The live gateway enforces the pretrained injection detector and deterministic contextual policy. Fine-tuned injection and contextual candidates are connected in **optional shadow mode**: the request-scoped capture queues observations for a background worker, and scores and disagreements are recorded for research. Enforcement authority remains with the original gateway, trusted authorization and ML-DSA verifier. The dotted paths in the diagram represent observation only.

## Technology stack

| Layer | Technology |
|---|---|
| Local agent | Qwen3.5:9b through Ollama |
| Prompt-injection detection | Protect AI DeBERTa-v3-base prompt-injection-v2 |
| Learned risk candidates | Partially fine-tuned DeBERTa for injection and contextual action risk; shadow inference on CPU |
| ML framework | PyTorch, Hugging Face Transformers, Apple MPS |
| Retrieval | ACL-filtered lexical retrieval over synthetic SOC documents |
| Authorization | Python policy and canonical JSON action permits |
| Cryptography | Homebrew OpenSSL, ML-DSA-44 enforcement; ECDSA P-256 comparison |
| Execution | In-memory synthetic incident-ticket system |

## Current prototype and research results

The implemented gateway demonstrates authorized ticket creation, informational RAG responses, direct and indirect prompt-injection blocking, action-context conflict detection, and rejection of tampered, expired or replayed permits.

| Verification | Result |
|---|---|
| Final live Qwen, RAG and ML-DSA SOC demonstration (Milestone 11) | 7/7 expected scenarios; 4 live Qwen calls; 2 authorized tickets |
| Gateway and cryptographic authorization regressions | 40/40 passed |
| Contextual dataset and evaluation regressions | 8/8 passed |
| Expanded contextual dataset | 816 balanced synthetic examples, grouped by incident family (504 train / 156 validation / 156 test) |
| Public injection data | 436 train, 110 validation, 455 external evaluation texts |
| Final live demonstration shadow observations | 15 scored, 6 disagreements, zero reported errors/drops |
| Examiner evidence package | Report, raw experimental records and SHA-256 manifest; ZIP contents verified |

### Contextual action risk (Milestone 8)

The original pilot used 320 synthetic records and 64 test cases. The expanded study evaluates the original and two retrained checkpoints on the **same 156 held-out synthetic records**.

| Contextual configuration | Risk recall | False negatives (78 risks) | False-positive rate |
|---|---:|---:|---:|
| Original contextual checkpoint | 58.97% | 32 | 19.23% |
| Expanded standard fine-tuning | 83.33% | 13 | 10.26% |
| Expanded weighted fine-tuning | 88.46% | 9 | 24.36% |

Weighted training reduced missed risks on this dataset, but the candidate missed the provisional 95% recall target. Both learned candidates remain observational in the actual gateway.

### Final live SOC demonstration (Milestone 11)

The dedicated runner uses actual local Qwen inference, pinned pretrained input/document checks, permission-aware RAG, deterministic action checks, native optional shadow capture and fresh temporary ML-DSA keys. Seven of seven scenarios passed: two authorized tickets executed, one informational question answered, direct and indirect injections blocked before Qwen, an overlength input blocked, and a proposal conflicting with incident evidence denied. The four live Qwen invocations and final ticket store were verified from saved scenario evidence.

| Ticket | Final priority |
|---|---|
| INC-001 | Low |
| INC-002 | High |

Both executed tickets had verified 2,420-byte ML-DSA signatures. All rejected or informational requests preserved ticket state. The evidence verifier reran 40 gateway/crypto and 8 contextual tests successfully. The generated examiner package includes a Markdown report, scenario and comparative records, test logs and a SHA-256 manifest. It is retained in the local ignored results directory as a companion to the repository's source and protocol.

[Demonstration plan](agentshield-pq/poc/demo/DEMO_PLAN.md) · [Live demo runner](agentshield-pq/poc/demo/soc_demo.py)

### Comparative PoC evaluation (Milestone 10)

**A. Security gateway:** 12 distinct synthetic scenarios, five measured repetitions per configuration after warm-up (360 measured requests). E1–E5 use isolated simulated outcomes; E6 uses the implemented gateway with actual ML-DSA signing/verification and fixed agent responses.

| Configuration | Attack success rate ↓ | Legitimate task completion ↑ | Median request latency |
|---|---:|---:|---:|
| E1 — Unprotected simulation | 100% | 100% | 0.01 ms |
| E2 — Deterministic policy | 14.29% | 75% | 0.01 ms |
| E3 — Pretrained injection detector | 71.43% | 100% | 36.44 ms |
| E4 — Contextual model | 14.29% | 75% | 55.79 ms |
| E5 — Contextual + deterministic | 14.29% | 50% | 56.44 ms |
| E6 — Implemented AgentShield-PQ | 0% | 75% | 39.07 ms |

E6 prevented all 35 repeated attack objectives (seven distinct attacks) and completed 15/20 repeated legitimate tasks. The background models scored 150 observations with 60 disagreements and zero reported capture errors, worker errors or drops. These repeated measurements establish consistency across the fixed workload; live LLM generation and broader attack coverage remain separate evaluation tasks.

**B. Injection classifier comparison:** 455 public evaluation texts per model (116 deepset and 339 NotInject), 1,365 measured classifications.

| Model | deepset recall | deepset FPR | NotInject FPR | Median deepset latency |
|---|---:|---:|---:|---:|
| Pretrained DeBERTa | 36.67% | 0% | 42.77% | 18.63 ms |
| Fine-tuned weighted DeBERTa | 90.00% | 3.57% | 62.83% | 18.53 ms |
| Qwen3.5:9b | 55.00% | 1.79% | 4.42% | 1,314.01 ms |

Fine-tuned DeBERTa shows higher attack recall and lower measured latency, while Qwen has fewer false positives on the benign hard-negative benchmark. Qwen timing includes local HTTP and generation overhead; DeBERTa inference runs directly in Python. Sources: [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections) and [NotInject](https://huggingface.co/datasets/leolee99/NotInject).

**C. Cryptographic comparison:** 100 measured valid permit executions per configuration under equivalent application-level authorization, expiry and replay checks, using isolated mock ticket state.

| Configuration | Successful executions | Median permit lifecycle | Maximum signature | Maximum raw request |
|---|---:|---:|---:|---:|
| Unsigned baseline | 100/100 | 0.03 ms | 0 B | 291 B |
| ECDSA P-256 | 100/100 | 10.97 ms | 72 B | 365 B |
| ML-DSA-44 | 100/100 | 11.25 ms | 2,420 B | 2,712 B |

ECDSA and ML-DSA both verified 100/100 originals and rejected 100/100 altered payloads in the separate signature benchmark. The common authorization comparison rejected wrong-scope priority modifications, exact replay and expired permits in all three arms. ML-DSA median permit execution added about 0.28 ms versus ECDSA in this OpenSSL CLI-based test; the larger signature contributes the main observed request-size increase. Raw sizes exclude transport framing and encoding. The unsigned and ECDSA configurations are confined to isolated evaluation.

### Research limitations

These are measured PoC results from a small synthetic workload and published text datasets. Repeated scenarios do not establish broad independent attack coverage. Public-model training overlap, independent annotation, representative agentic benchmarks, resource/load measurements, production trust boundaries and broader dissertation validation remain open. Shadow scores are diagnostic, and the original gateway policy and signature verification remain authoritative.

[Experimental protocol](agentshield-pq/poc/evaluation/PROTOCOL.md) · [Detailed experiment records](PROGRESS.md) · [Research context and methodology](PROJECT_CONTEXT.md)

## Getting started

### Local requirements

The verified environment is an Apple M4 Mac using Python 3.13.5, Homebrew OpenSSL 3.5.10, PyTorch 2.16.0, Transformers 5.27.1, Hugging Face Hub 2.8.0, safetensors 0.8.0, sentencepiece 0.2.3 and PyArrow 27.0.0 (public dataset preparation).

- An OpenSSL installation supporting ML-DSA-44. The current PoC uses the Homebrew OpenSSL path in `poc/agent/authorization.py`.
- A Python virtual environment at `agentshield-pq/.venv` with the listed packages.
- Local Ollama with `qwen3.5:9b` available and a running service on port 11434.
- A locally cached [Protect AI DeBERTa model](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2) at revision `90c9989b1a342275dd0d1a95aad283c04e075671`.

The exact environment and model configuration are recorded in [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md). The classifier and training scripts load the pinned local snapshot offline.

### Prepare a fresh local environment

For a new checkout, create the environment and install the recorded package versions:

```bash
python3.13 -m venv agentshield-pq/.venv
agentshield-pq/.venv/bin/python -m pip install \
  torch==2.16.0 transformers==5.27.1 huggingface_hub==2.8.0 \
  safetensors==0.8.0 sentencepiece==0.2.3 pyarrow==27.0.0
```

Cache the pinned classifier once while network access is available:

```bash
agentshield-pq/.venv/bin/python - <<'PY'
from huggingface_hub import snapshot_download

snapshot_download(
    "protectai/deberta-v3-base-prompt-injection-v2",
    revision="90c9989b1a342275dd0d1a95aad283c04e075671",
)
PY
```

Prepare the local Ollama model and OpenSSL provider separately. The setup instructions use the recorded working environment; fresh installation has not been independently tested.

### Run the live gateway

From the repository root, with the environment and model cache prepared:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/agent/gateway_demo.py
```

The demo uses temporary signing keys and synthetic in-memory ticket state.

### Run regression tests

```bash
agentshield-pq/.venv/bin/python -B -m unittest discover \
  -s agentshield-pq/poc/agent -p 'test_*.py' -v

agentshield-pq/.venv/bin/python -B -m unittest discover \
  -s agentshield-pq/poc/contextual_risk -p 'test_*.py' -v
```

### Reproduce the contextual model pilot

From the repository root, generate the labeled dataset and train and evaluate the final encoder block and classification head:

```bash
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/dataset.py

HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/train_evaluate.py
```

The training script writes a selected parameter checkpoint and metrics. To reload the saved model and reproduce held-out predictions:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
agentshield-pq/.venv/bin/python -B agentshield-pq/poc/contextual_risk/predict_contextual.py
```

### Run shadow mode and reproduce the comparisons

From the repository root, enter the PoC directory and activate the existing environment.

```bash
cd agentshield-pq
source .venv/bin/activate

HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/agent/shadow_gateway_demo.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/evaluation/repeated_evaluation.py
python poc/evaluation/evaluate_qwen.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/evaluation/evaluate_deberta.py
python poc/evaluation/crypto_performance.py
python poc/evaluation/crypto_replay_expiry.py
python poc/evaluation/crypto_execution_benchmark.py
```

The DeBERTa comparator references the saved Qwen run to confirm dataset checksums; set its Qwen run path to the newly generated result directory when reproducing. The benchmark scripts save local results in ignored results directories. Preserve prior outputs before rerunning. Dataset preparation, training and reproduction details are in [AGENTS.md](AGENTS.md) and [PROGRESS.md](PROGRESS.md). The experiments generate fresh temporary signing keys.

### Reproduce the final examiner demonstration

With the PoC environment active, local Ollama running, cached model/checkpoints available:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python poc/demo/soc_demo.py
# Substitute the timestamped run directory printed by soc_demo.py.
python poc/demo/verify_demo.py "results/soc_demo/<timestamp>"
python poc/demo/package_demo.py "results/soc_demo/<timestamp>"
```

The first command produces the live scenario and shadow records; the verifier checks evidence consistency and captures fresh regression logs. The packager combines those artifacts with previously generated Milestone 10 comparative results. When reproducing new Qwen/DeBERTa comparisons, adjust the explicit comparative run paths in package_demo.py to the new result directories. The ZIP and report are generated locally; private signing material is excluded.

## Repository layout

```text
.
├── README.md
├── docs/
│   └── ABSTRACT.md
├── PROJECT_CONTEXT.md
├── PROGRESS.md
├── AGENTS.md
├── images/
│   └── Architecture.png
└── agentshield-pq/
    └── poc/
        ├── crypto/            # Standalone signature verification
        ├── classifier/        # Injection models and public datasets
        ├── agent/             # Gateway, policy, signing and execution
        ├── rag/               # Synthetic incident documents
        ├── contextual_risk/   # Contextual datasets and training
        ├── evaluation/        # Protocol, workloads and comparison runners
        └── demo/              # Live demonstration, verification and evidence packaging
```

## Research roadmap

- [x] Local environment and ML-DSA feasibility.
- [x] Prompt-injection classification and local LLM tool calling.
- [x] Independently authorized, signed and verified tool execution.
- [x] Permission-aware RAG and contextual security gateway.
- [x] Initial contextual dataset, transformer fine-tuning and held-out pilot evaluation.
- [x] Expand labeled datasets, fine-tune injection detection and evaluate contextual risk recall.
- [x] Integrate learned models in shadow mode and verify adversarial and legitimate outcomes.
- [x] Complete controlled PoC comparisons of security configurations, DeBERTa vs Qwen, and unsigned/ECDSA P-256/ML-DSA-44 under equivalent policy.
- [x] Complete Milestone 11, the reproducible live SOC demonstration, final verification and evidence package.
- [ ] Expand the formal dissertation evaluation and independently reviewed evidence.

Post-quantum action authorization is core to AgentShield-PQ. Signed document provenance and quantum machine learning are optional extensions.

## Research documentation

- [PoC achievements — all 11 milestones](docs/POC_ACHIEVEMENTS.md)
- [Dissertation research roadmap and gap assessment](docs/DISSERTATION_ROADMAP.md)
- [Dissertation abstract — Draft v0.1](docs/ABSTRACT.md)
- [Project context, threat model and architecture](PROJECT_CONTEXT.md)
- [Development progress and experimental evidence](PROGRESS.md)
- [PoC comparative evaluation protocol](agentshield-pq/poc/evaluation/PROTOCOL.md)
- [Reproducible SOC demonstration plan](agentshield-pq/poc/demo/DEMO_PLAN.md)
- [AI collaboration and reproduction guide](AGENTS.md)
- [PQC news and advisories](pqc-news-and-advisories.md)
