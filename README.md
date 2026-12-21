# AgentShield-PQ

**Context-aware AI security gateway for agentic RAG applications using post-quantum cryptographic authorization.**

AgentShield-PQ is an M.Tech dissertation project exploring how AI agents can be prevented from exceeding authorized user intent when their inputs, retrieved documents or delegated actions are manipulated.

The prototype combines transformer-based security classifiers, permission-aware retrieval, contextual action-risk checks, independent authorization and ML-DSA-44 signed action permits. It uses a simulated Cybersecurity Operations (SOC) assistant to demonstrate legitimate and adversarial workflows.

**Status:** Working local proof of concept with pilot model evaluation. Further model development and comparative security experiments are in progress.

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
```

[View the detailed architecture diagram](images/Architecture.png).

The agent proposes an operation. Independent policy validates the operation, a trusted signer binds the approved parameters to a permit, and the verifier checks the permit before creating a synthetic ticket. Permits use the Module-Lattice-Based Digital Signature Algorithm (ML-DSA), standardized in [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final).

The live gateway evaluates contextual risk using deterministic checks, with a fine-tuned contextual transformer available as an offline research model for subsequent evaluation.

## Technology stack

| Layer | Technology |
|---|---|
| Local agent | Qwen3.5:9b through Ollama |
| Prompt-injection detection | Protect AI DeBERTa-v3-base prompt-injection-v2 |
| Contextual risk research | Partially fine-tuned DeBERTa transformer |
| ML framework | PyTorch, Hugging Face Transformers, Apple MPS |
| Retrieval | ACL-filtered lexical retrieval over synthetic SOC documents |
| Authorization | Python policy and canonical JSON action permits |
| Cryptography | Homebrew OpenSSL, ML-DSA-44 |
| Execution | In-memory synthetic incident-ticket system |

## Current prototype and research results

The implemented gateway demonstrates authorized ticket creation, informational RAG responses, direct and indirect prompt-injection blocking, action-context conflict detection, and rejection of tampered, expired or replayed permits.

| Verification | Result |
|---|---|
| Live classifier-gated RAG and ML-DSA workflow | 7/7 expected scenarios |
| Gateway and cryptographic authorization regression tests | 30/30 passed |
| Contextual dataset and evaluation regression tests | 8/8 passed |
| Contextual-risk dataset | 320 balanced synthetic examples, split by incident family |
| Saved contextual model checkpoint | All 64 held-out predictions reproduced on reload |

The first contextual transformer pilot evaluates **64 held-out synthetic examples**. The positive class is RISK.

| Configuration | Accuracy | Risk recall | Risk F1 | False-positive rate |
|---|---:|---:|---:|---:|
| Pretrained input/document injection gate | 57.81% | 15.63% | 27.03% | 0.00% |
| Pretrained transformer on full context | 64.06% | 75.00% | 67.61% | 46.88% |
| Deterministic contextual checks | 68.75% | 87.50% | 73.68% | 50.00% |
| Existing gateway baseline | 75.00% | 100.00% | 80.00% | 50.00% |
| Fine-tuned contextual transformer | 82.81% | 68.75% | 80.00% | 3.13% |

The fine-tuned model reduces false positives in this controlled dataset but misses ten risky cases. The live gateway retains independent authorization and the pretrained injection gate. These preliminary synthetic-data measurements motivate representative external evaluation and full end-to-end benchmarking.

[Detailed experiment records](PROGRESS.md) · [Pilot metrics and evaluation configuration](agentshield-pq/poc/contextual_risk/artifacts/metrics.json)

## Getting started

### Local requirements

The verified environment is an Apple M4 Mac using Python 3.13.5, Homebrew OpenSSL 3.5.10, PyTorch 2.16.0, Transformers 5.27.1, Hugging Face Hub 2.8.0, safetensors 0.8.0 and sentencepiece 0.2.3.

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
  safetensors==0.8.0 sentencepiece==0.2.3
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
        ├── classifier/        # Pretrained injection classifier
        ├── agent/             # Gateway, policy, signing and execution
        ├── rag/               # Synthetic incident documents
        └── contextual_risk/   # Dataset, training and evaluation
```

## Research roadmap

- [x] Local environment and ML-DSA feasibility.
- [x] Prompt-injection classification and local LLM tool calling.
- [x] Independently authorized, signed and verified tool execution.
- [x] Permission-aware RAG and contextual security gateway.
- [x] Initial contextual dataset, transformer fine-tuning and held-out pilot evaluation.
- [ ] Expand labeled datasets, fine-tune injection detection and improve contextual risk recall.
- [ ] Assess the learned models in the gateway with adversarial and legitimate scenarios.
- [ ] Compare pretrained/fine-tuned DeBERTa with Qwen-based classification, evaluate security controls, and benchmark unsigned, ECDSA P-256 and ML-DSA-44 under equivalent policies.
- [ ] Complete the reproducible SOC demonstration and dissertation evaluation.

Post-quantum action authorization is core to AgentShield-PQ. Signed document provenance and quantum machine learning are optional extensions.

## Research documentation

- [Dissertation abstract — Draft v0.1](docs/ABSTRACT.md)
- [Project context, threat model and architecture](PROJECT_CONTEXT.md)
- [Development progress and experimental evidence](PROGRESS.md)
- [AI collaboration and reproduction guide](AGENTS.md)
- [PQC news and advisories](pqc-news-and-advisories.md)
