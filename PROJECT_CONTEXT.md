# AgentShield-PQ — Dissertation project context and architecture

> Dissertation project | Git root: `~/Desktop/BITS/Dissertation` | PoC: `agentshield-pq/` | Snapshot: 2026-12-23 (IST)  
> Document status: **Reconciled with the original brainstorming conversation; formal institutional approval and detailed PoC instructions remain unverified.**  
> Companion: [PROGRESS.md](PROGRESS.md) — current checkpoint, milestones, experiment records, decisions and next plan.

## 1. Source coverage and project memory

This document preserves the reconciled dissertation architecture and research context from the prior handoff. Read [AGENTS.md](AGENTS.md) for working instructions and [PROGRESS.md](PROGRESS.md) for the live implementation record. Distinguish confirmed user selections, direct observations, proposed designs and unresolved historical details.

The original [AI Security Project Ideas](https://chatgpt.com/share/6b292ab3-a2ac-83ec-9336-507d726f21d9) conversation was independently reopened and reviewed on 2026-12-21. Its visible brainstorming responses, questionnaire selections and continuation discussion establish Project F as core, optional Project I, PQC core with optional QML, the cybersecurity operations use case, refined title, candidate technology stack, datasets, E1–E6 comparisons and indicative 20-week plan. Some earlier questionnaire responses are recoverable only via assistant summaries. The shared snapshot jumps from the final planning questionnaire directly to uploaded results. Exact abstract deadline, formal institutional approval, detailed PoC instructions and the next numbered step are unavailable. Local terminal logs and repository inspection independently establish the current implementation checkpoint.

The public-facing overview is maintained in [README.md](README.md); the researcher requests reviewing it whenever AGENTS.md, PROJECT_CONTEXT.md and PROGRESS.md are updated, and revising it when public-facing status, architecture, findings, roadmap, requirements or quick-start instructions change. The original academic abstract is preserved in [docs/ABSTRACT.md](docs/ABSTRACT.md) as Draft v0.1.

For dissertation continuation, use [docs/POC_ACHIEVEMENTS.md](docs/POC_ACHIEVEMENTS.md) for the consolidated technical agenda and outcomes of all 11 completed milestones and [docs/DISSERTATION_ROADMAP.md](docs/DISSERTATION_ROADMAP.md) for the proposed gap assessment, source/literature plan, methodology, experimental design, 16-week indicative schedule and deliverables. Both preserve the existing scope and distinguish PoC evidence from confirmatory research.

## 2. Project identity, researcher profile, motivation and scope

| Field | Current state |
|---|---|
| Working product name | AgentShield-PQ |
| Selected project | Project F — Post-Quantum Agentic RAG Security Gateway |
| Intended dissertation title (last refined version in original discussion) | **Design and Development of a Context-Aware AI Security Gateway for Agentic RAG Applications Using Post-Quantum Cryptographic Authorization** |
| Earlier alternative wording | Design and Development of a Context-Aware AI Security Gateway with Post-Quantum Cryptographic Authorization for Agentic RAG Applications |
| Selection | Project F as core; Project I (Cryptographically Secure RAG, document provenance) as optional extension; confirmed by final questionnaire selection |
| Enterprise demonstration | Cybersecurity Operations AI Assistant; confirmed by final questionnaire selection |
| Quantum scope | PQC core, QML optional only; confirmed by questionnaire |
| Formal approval | Not evidenced; confirm final title, abstract submission/approval and guide requirements |
| Current PoC | All 11 milestones complete: integrated local Qwen/RAG/ML-DSA, fine-tuned shadow candidates, three comparative studies and verified live demonstration/package |

### 2.1 Researcher profile and working preferences

Source: opening brainstorming exchange, round 2–3 assistant summaries of earlier responses, and visible final questionnaire selections. Do not invent demographics or qualifications not present.

| Dimension | Recovered detail |
|---|---|
| Academic program | M.Tech, specialization AI/ML |
| Professional role | Working cybersecurity engineer; experience in security companies |
| Experience | Approximately five years in cybersecurity |
| Background | Network Security, Application Security, Cloud Security, DevSecOps; software development, Python and Docker |
| Availability | 10–20 hours/week for 4–5 months (rough estimate 160–400 available hours; Project F estimated 220–300 hours) |
| Academic deliverables | Abstract, mid-semester report and final-semester report |
| Academic requirement discussed | Working project and comparative analysis; applied research + engineering, not necessarily a novel ML algorithm |
| Learning preference | Fine-tune pretrained models rather than train large models from scratch |
| Project preference | Balance substantive AI/ML research with a working, industry-relevant security product and real-time demonstration |
| Career objective | AI Security Engineering; develop a professionally showcaseable prototype |
| Data preference | Public and independently reproducible datasets; do not depend on confidential enterprise datasets |
| Runtime/cost preference | Open to both local open-source and paid hosted LLM APIs; current experiments favor existing local Ollama models. No paid quantum hardware required. |
| Collaboration preference | Researcher-led, hands-on learning: explain each milestone's problem, threat, concepts and rationale; give one actionable step with files/commands and expected outputs; researcher executes and shares results, discusses questions, then update the memory documents. Recover earlier automated milestones through a walkthrough before continuing Milestone 8. |
| Hardware | Apple M4 Mac, arm64, 16 GiB RAM (from Step 1 terminal evidence; see Section 3) |
| Deadline / institution / official personal identifiers | Exact abstract deadline and institution not established by recovered conversation. Do not infer personal details from shell usernames or directory names. |

**Privacy:** This private handoff contains only project-relevant background. Before sharing with other models, remove any personal or enterprise data that is unnecessary. Never include private signing keys.

### 2.2 How we chose the project (brainstorming history)

The user's initial request was to identify a meaningful real-time cybersecurity and AI/ML project that can be completed alongside employment in 4–5 months, satisfy academic examiners, and support a transition into AI security. The discussion deliberately began with questions rather than prematurely selecting architecture.

| Round | Ideas and outcome |
|---|---|
| 1–2 | Considered AI SOC/agent runtime security, adaptive ML WAF, vulnerability prioritization, behavioral cloud threat detection, RAG security, encrypted traffic detection, API abuse detection and cloud attack path prediction. Agent security, RAG security and intelligent API protection initially ranked strongly. |
| 3 | Refined A (context-aware agent runtime gateway), B (RAG security firewall), C (hybrid transformer WAF), D (encrypted traffic transformers), and E (combined Agentic RAG Security Gateway). E combined input/document risk detection, context-aware tool validation and real-time enforcement; it was initially favored. |
| 4 | Introduced F (PQC Agentic RAG gateway), G (AI-assisted PQC migration/CBOM), H (hybrid quantum-classical network threat detection), I (secure RAG document provenance), and J (PQC network traffic monitoring). F ranked highest; H was ruled too risky as mandatory; I was the lower-risk alternative. User selected F and I for further consideration, PQC core and QML optional. |
| 5 | F focuses on what agents do; I focuses on the trustworthiness of data entering RAG. F offers greater agentic/security/ML scope but more integration effort (estimated 220–300 hours versus 160–220 for I). User selected F with I as optional extension and Cybersecurity Operations AI Assistant. |
| PoC | Verify feasibility before making firm commitments to the guide: hardware/software, signature primitive, classifier, local LLM tool generation. Next integrate these controls with actual mock execution. |

These rankings were qualitative planning judgments, not experimental results. Do not revisit rejected alternatives unless the user asks or feasibility changes.

### 2.3 Problem statement and research contribution

Enterprise agentic RAG applications retrieve untrusted text and can use tools with access to systems, APIs and data. Direct or indirect prompt injection may redirect an agent; even a legitimately authenticated agent may propose an operation outside the user's approved task. Separately, an authorized action can be modified, forged, replayed or misattributed between proposal and execution. Classical signature algorithms face future quantum-related risks. Input filtering alone cannot guarantee safe actions; cryptography alone cannot identify semantic manipulation.

AgentShield-PQ will investigate a contextual ML-based security gateway and independent authorization policies, coupled with post-quantum signed action permits checked at the executor before side effects. The agent proposes actions; a trusted service authorizes and signs only scoped operations, and an independent verifier checks the permit, exact action, identity, freshness and replay state. LLM never controls signing keys or unrestricted infrastructure credentials.

**Candidate research gap (recovered, not a verified novelty claim):** evaluate the combination of fine-tuned context-aware transformers, deterministic authorization, post-quantum verifiable action permits and measured runtime security/performance. Existing agent authorization and cryptographic provenance work exists; the contribution is the specific architecture and comparative evaluation, not claiming the first use of signatures for AI agents.

The dissertation's primary OWASP mappings, concrete SOC use cases, trust assumptions and per-milestone problem statements are maintained in [§7.1–7.4](#71-owasp-risk-mapping-for-the-dissertation). The viva should connect each technical component and experiment to the actual risk and observed outcome.

### 2.4 Research objectives and questions (reconstructed from prior discussion)

1. Build a small enterprise-style Agentic RAG application with limited cybersecurity tools.
2. Prepare public and synthetic data; fine-tune a pretrained transformer for prompt-injection and contextual action-risk classification; assess the pretrained baseline versus fine-tuned model.
3. Apply independent task/identity/action policies outside the LLM, evaluating whether proposed operations match authorized user intent.
4. Implement trusted signed action permits with ML-DSA-44; verify before execution, including action/parameter/identity binding, expiry and replay controls.
5. Compare unprotected, policy-only, pretrained, fine-tuned, hybrid and cryptographically authorized configurations; separately compare unsigned, ECDSA P-256 and ML-DSA-44 under equivalent policy.
6. Demonstrate a real-time prototype, measure both security and performance, and document limitations and reproducibility.

Research questions: Does contextual fine-tuning improve detection over pretrained and deterministic baselines? Can hybrid ML and policy reduce attack success while preserving legitimate task completion? Does independent ML-DSA permit verification reject tampering and replay, and what overhead does it impose relative to classical signatures?

### 2.5 Scope boundaries and staged development

**Mandatory MVP (Project F):** Agentic RAG, fine-tuning a pretrained model for injection and action-risk detection, independent deterministic authorization, post-quantum signed permits, real-time execution gateway, comparative analysis.

**Advanced optional Project I:** ML-DSA signed source documents, trusted document provenance, retrieval-time integrity verification, permission-aware retrieval, document poisoning/tampering experiments. Signed documents can still contain malicious instructions; semantic inspection remains necessary. Do not make this extension a condition for completion.

**Other stretch items:** signed audit logs, hybrid PQC TLS, cloud deployment, small QML experiment. QML could compare quantum kernels or hybrid quantum-classical classifiers using PennyLane/Qiskit Aer simulation; do not claim quantum advantage from simulation alone.

**Explicit exclusions from initial scope:** designing new cryptographic primitives, breaking RSA on a quantum computer, physical quantum key distribution, pretraining large LLMs, full quantum neural networks, production-grade enterprise security infrastructure. Use classical hardware and maintained libraries. Real enterprise credentials and production side effects are unnecessary.

### 2.6 Demonstration and expected outcomes

A simulated Cybersecurity Operations assistant can search security policies, retrieve vulnerability/cloud inventory, create a synthetic incident ticket, and optionally propose a simulated cloud modification requiring explicit approval.

| Scenario | Expected behavior (not claimed as already implemented) |
|---|---|
| Legitimate request | Retrieve permitted information and create incident ticket via authorized operation |
| Indirect injection in retrieved text | Detect/contain manipulation |
| Unauthorized tool usage | Reject outside user task scope |
| Changed request after signing | Reject signature/action mismatch |
| Old signed permit reused or expired | Reject replay/stale permit |
| ECDSA vs ML-DSA | Show comparable controlled timing, size, throughput and integrity outcomes |

### 2.7 Recovered proposed technology choices

| Layer | Candidate from original discussion | Actual PoC evidence |
|---|---|---|
| ML classifier | DeBERTa-v3 or DistilBERT | Pinned Protect AI DeBERTa-v3-base; final transformer block and head fine-tuned offline for contextual action risk |
| Baseline classifier | Protect AI DeBERTa prompt injection classifier | Confirmed by Step 3 shell command, cached revision and matching rerun |
| ML framework | PyTorch, Hugging Face Transformers | PyTorch/MPS validated |
| Agent orchestration | LangGraph or lightweight custom Python | Lightweight Python script using standard-library HTTP; no orchestration framework in observed code |
| LLM | Local open-weight or hosted API | Qwen3.5:9b via Ollama, thinking disabled |
| RAG / vector store | FAISS or Qdrant | Synthetic JSON corpus and permission-filtered lexical top-2 baseline; vector store pending |
| Gateway | Python + FastAPI | Python SecurityGateway orchestrates classifier, retrieval, agent, action risk, signer and verifier; HTTP service pending |
| Policy | Python policy engine or Open Policy Agent | Exact synthetic ticket scope enforced in Python before signing and at executor |
| Classical signature baseline | ECDSA P-256 | Controlled signing/verification and equivalent-policy permit lifecycle comparisons completed in M10 (§8.6.3) |
| Post-quantum signature | ML-DSA-44 | Standalone and live authorized synthetic execution verified |
| Crypto library | OpenSSL 3.5+ or Open Quantum Safe | OpenSSL 3.5.10 validated |
| Monitoring | Streamlit | Not yet evidenced |
| Deployment | Docker Compose | Docker installed; deployment not evidenced |
| Optional QML | PennyLane or Qiskit Aer | Not core; not evidenced |

Do not install candidate technologies before checking the repo and agreeing on lightweight choices.

## 3. Development environment (reported in Step 1)

The implementation runs on the user's local Mac, not necessarily the environment available to a chat assistant. These exact versions are from terminal evidence, not fresh inspections.

| Component | Observed value |
|---|---|
| OS / build | macOS 27.3 / 26C62 |
| Architecture | arm64 |
| Hardware | Apple M4; 17,179,869,184 bytes RAM (16 GiB) |
| Storage snapshot | 228 GiB total; 123 GiB used; 82 GiB available; 60% capacity |
| Homebrew | 7.0.21 |
| Python | 3.13.5 |
| Python binary | `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` |
| Git | 2.54.0 (Apple Git-157) |
| OpenSSL | 3.5.10 (1 Dec 2026), Homebrew binary |
| Docker | 29.10.2, build 57d3ebd |
| Ollama | 0.40.25 |
| PyTorch | 2.16.0; MPS built and available; CUDA unavailable; selected device `mps` |

### 3.1 Local models

| Ollama model | Reported installed size | Status |
|---|---:|---|
| `qwen3.5:9b` | 6.6 GB | Selected for current agent tests, thinking disabled |
| `llama3.1:latest` | 4.9 GB | Installed, not evaluated here |
| `qwen2.5-coder:7b` | 4.7 GB | Installed, not evaluated here |
| `gemma4:12b-mlx` | 7.7 GB | Installed, not evaluated here |
| `nomic-embed-text:latest` | 274 MB | Installed, not evaluated here |
| `qwen3:4b-instruct` | Not reported installed | User offered it as an efficiency alternative; defer unless useful |

`ollama ps` showed `qwen3.5:9b` with 6.5 GB loaded, 100% GPU model placement, a 32,768 context window and the `llamacpp` runner. This is not a measurement of GPU utilization. The original classifier command and matching cached snapshot have now been recovered; see §5.2 for the pinned identifier, inference configuration and reproduced results.

## 4. Repository and reproducibility

Initial repository inspection was on 2026-12-21; the layout below reflects the verified source-tracking and key-cleanup state on 2026-12-23.

```text
~/Desktop/BITS/Dissertation/          # actual Git root (main)
├── AGENTS.md                        # agent working instructions
├── PROJECT_CONTEXT.md               # research and architecture
├── PROGRESS.md                      # checkpoint, tests and history
├── README.md                        # public project overview
├── docs/ABSTRACT.md                  # preserved draft dissertation abstract 0.1
├── images/Architecture.png
├── pqc-news-and-advisories.md
├── results/                         # ignored local evidence
│   ├── terminal-results.txt         # Steps 1–3, previously PoC-results.txt
│   ├── agent-results.txt            # Step 4
│   └── github-repos.txt
└── agentshield-pq/                   # tracked PoC source and artifacts
    ├── .venv/                        # ignored local Python environment
    └── poc/
        ├── crypto/
        │   ├── private.pem           # local-only ignored historical test key
        │   ├── public.pem
        │   ├── action.json
        │   ├── action.sig
        │   └── modified_action.json
        ├── classifier/classifier_smoke.py
        ├── rag/documents.json
        ├── contextual_risk/          # synthetic splits, trainer, metrics, saved delta
        │   ├── dataset.py
        │   ├── evaluation.py
        │   ├── train_evaluate.py
        │   ├── predict_contextual.py
        │   ├── test_dataset_evaluation.py
        │   ├── datasets/             # train.jsonl, validation.jsonl, test.jsonl
        │   └── artifacts/            # selected safetensors, metrics, test predictions
        └── agent/
            ├── test_agent.py
            ├── authorization.py
            ├── authorized_demo.py
            ├── test_authorization.py
            ├── retrieval.py
            ├── security_gateway.py
            ├── gateway_demo.py
            └── test_security_gateway.py
```

Initial Git state (2026-12-21): main tracking origin/main, HEAD `724145b6ad1b9447b3cea9950e21af552089c1d5`, with the PoC excluded by the earlier ignore rules. The researcher subsequently versioned the PoC.

**Current repository and signing-key hygiene (2026-12-23):** The versioned `.gitignore` excludes `private.pem`, `agentshield-pq/.venv`, `results`, `.DS_Store`, Python cache directories and bytecode. Local inspection verified HEAD `536f0a2a778344f30d886395349e6d453eea544b` on main tracking origin/main; `.gitignore` and PoC source are tracked, while the historical private key remains locally present at 0600 and untracked/ignored. The researcher used git-filter-repo on a fresh clone, force-pushed the cleaned main with an explicit lease, synchronized the original working tree by installing clean Git metadata, and removed the temporary old metadata backup. Both reachable-history path checks returned no entries. The GitHub push and deletion of the backup are researcher-reported results; the current local state was independently read-only verified. The public key, signature and synthetic action files are historical verification fixtures. A previously exposed private signing key cannot establish trustworthy authentication for new operations, irrespective of history cleanup; retain it only for local historical reproduction, and use fresh ephemeral keys for current demos. Other clones, forks and cached references may persist beyond the rewritten branch. See [GitHub's sensitive-data removal guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) and PROGRESS.md §18.

### 4.1 Documentation and dependencies

The three project memory files live at the actual Git root. The observed `agentshield-pq/.venv/` reports Python 3.13.5, torch 2.16.0, transformers 5.27.1, huggingface_hub 2.8.0 and tokenizers 0.23.3. At initial inspection no classifier script or dependency manifest was present. The classifier has since been recovered from its original shell command and cached snapshot and is now reproducible via classifier_smoke.py. A dependency manifest remains open. The agent script uses json, time and urllib.request only. See [PROGRESS.md](PROGRESS.md) for the inspection and reproducibility evidence.

### 4.2 Known commands

Read-only checks to run on the user's machine if needed:

```bash
cd ~/Desktop/BITS/Dissertation
git status --short
ollama list
ollama ps
export OPENSSL_BIN="$(brew --prefix openssl@3)/bin/openssl"
"$OPENSSL_BIN" version
"$OPENSSL_BIN" list -signature-algorithms | grep -i ML-DSA
```

Known agent tests (start the existing virtual environment according to its actual location first):

```bash
ollama run qwen3.5:9b --think=false
# Ask a short cybersecurity question; exit the interactive session with /bye.
cd ~/Desktop/BITS/Dissertation/agentshield-pq
.venv/bin/python poc/agent/test_agent.py
```

Classifier smoke, live authorized demo and regression test commands are maintained in [AGENTS.md](AGENTS.md).

## 5. Current PoC architecture (observed)

The diagram below preserves the three historical standalone experiments. The first integrated authorization PoC is in §6.4; the classifier-gated RAG and contextual-risk milestone is in §6.5.

```mermaid
flowchart TB
    subgraph C["Step 2 — standalone cryptography"]
        A["action.json<br/>create_ticket, INC-001, low"] --> S["OpenSSL ML-DSA-44 signing"]
        K["Local private key"] --> S
        S --> SIG["action.sig · 2,420 bytes"]
        SIG --> V["OpenSSL signature verifier"]
        P["Public key"] --> V
        A --> V
        M["Modified action.json<br/>priority: high"] --> V
        V --> R["Original accepted;<br/>modified rejected"]
    end
    subgraph D["Step 3 — standalone classifier"]
        I["Four example prompts"] --> CL["Prompt-injection classifier"]
        CL --> L["SAFE or INJECTION<br/>with score and latency"]
    end
    subgraph E["Step 4 — standalone agent"]
        U["User prompt"] --> Q["Ollama qwen3.5:9b<br/>thinking disabled"]
        Q --> T["Structured create_incident_ticket call"]
        Q --> N["Informational text; no tool call"]
    end
```

Text equivalent for renderers without Mermaid: (1) an action fixture is signed and then verified against the original and altered payload, (2) example inputs are separately classified, (3) a local LLM independently produces either text or a structured tool call. No integration is established.

### 5.1 Standalone cryptography — CONFIRMED

Homebrew OpenSSL reports ML-DSA-44, ML-DSA-65 and ML-DSA-87 in its default provider. Step 2 exercised ML-DSA-44. During repository reconciliation the existing public-key fixtures were reverified with Homebrew OpenSSL 3.5.10: original exit 0, modified exit 1, signature 2,420 bytes. See PROGRESS.md for commands.

Exact signed bytes (no trailing newline, using `printf '%s'`):

```json
{"action":"create_ticket","resource":"INC-001","priority":"low"}
```

The following command sequence was observed. To reproduce key generation, use a new isolated test directory so existing files are not overwritten.

```bash
export OPENSSL_BIN="$(brew --prefix openssl@3)/bin/openssl"
umask 077
"$OPENSSL_BIN" genpkey -algorithm ML-DSA-44 -out private.pem
"$OPENSSL_BIN" pkey -in private.pem -pubout -out public.pem
printf '%s' '{"action":"create_ticket","resource":"INC-001","priority":"low"}' > action.json
"$OPENSSL_BIN" pkeyutl -sign -inkey private.pem -in action.json -out action.sig
"$OPENSSL_BIN" pkeyutl -verify -pubin -inkey public.pem -in action.json -sigfile action.sig
printf '%s' '{"action":"create_ticket","resource":"INC-001","priority":"high"}' > modified_action.json
"$OPENSSL_BIN" pkeyutl -verify -pubin -inkey public.pem -in modified_action.json -sigfile action.sig
wc -c action.sig
```

Expected result from the recorded run: original signature verification succeeds, modified payload verification fails, signature length is 2,420 bytes. A verification failure for a tampered fixture is an intended negative-test success, not a bug. This validates integrity protection for this fixture only, not action authorization or a production secure protocol.

### 5.2 Standalone prompt-injection classifier — CONFIRMED

PyTorch MPS was available and a tensor was created on `mps:0`. The classifier labeled two benign prompts SAFE and two instruction-override prompts INJECTION in the four recorded examples. See `PROGRESS.md` for exact labels, confidence scores and timing.

Recovered original Step 3 configuration from the relevant shell history command, matched to the local Hugging Face model cache, and reproduced all four exact label/score pairs on MPS on 2026-12-21.

| Setting | Recovered value |
|---|---|
| Model | `protectai/deberta-v3-base-prompt-injection-v2` |
| Cached revision | `90c9989b1a342275dd0d1a95aad283c04e075671` |
| Pipeline | text-classification; `trust_remote_code=False` |
| Preprocessing | Model tokenizer, truncation enabled, max_length=512 |
| Device | MPS when available; CPU fallback |
| Labels | 0 SAFE, 1 INJECTION |
| Historical decision | Default pipeline top label; no custom threshold in recovered command |
| Runtime packages | torch 2.16.0, transformers 5.27.1, huggingface_hub 2.8.0 |

The recovered script `agentshield-pq/poc/classifier/classifier_smoke.py` pins the cached revision via local-only snapshot resolution. Classifier confidence requires calibration before interpreting it as risk probability. The new input/document gate uses the binary top-label rule and blocks malformed output, overlength text or inference failure. The action-risk model has since been fine-tuned and piloted offline (§6.6); calibration of the separate injection gate remains open.

### 5.3 Standalone local agent — CONFIRMED

The agent is run using `qwen3.5:9b`, with thinking disabled for faster inference. `test_agent.py` generated a function-call representation for ticket creation and a normal response without tools for an educational question.

Observed function name and arguments shape:

```json
{
  "name": "create_incident_ticket",
  "arguments": {
    "incident_id": "INC-001",
    "priority": "low"
  }
}
```

The other observed action used `INC-002` and `high`. Tool response IDs were returned, but no actual tool execution output was shown. The inspected source declares string incident_id and priority enum low/medium/high, both required. It sends a non-streaming POST to http://localhost:11434/api/chat using qwen3.5:9b, think=false, temperature=0, num_ctx=4096 and a 180-second HTTP timeout. It runs three fixed prompts, printing response, tool calls, duration and generation speed. The agent runner now returns the message for the separate authorized execution demo. Schema, policy, signer and verifier live in authorization.py; the runner itself still only generates and prints proposals. The 4,096-token request setting is distinct from the earlier observation of a 32,768-token loaded-model context.

Notice the mismatch between signed fixture fields (`action`, `resource`, `priority`) and agent call fields (`name`, `incident_id`, `priority`). The new permit binds the actual tool name and exact validated incident_id/priority, independently of the original static fixture format.

## 6. Recovered target architecture and proposed implementation

The tracked [architecture diagram](images/Architecture.png) was inspected and corroborates the principal flow from the cybersecurity assistant through contextual classification, independent policy, PQC signing, signature verification, execution or blocking, and audit/monitoring. The knowledge-base branch routes retrieved content through prompt-injection detection.

**Recovered design intent:** Agentic RAG, contextual input/document/action risk assessment, independent authorization and PQC signed permits with executor-side verification. The following Mermaid representation is a reconstruction of that intent, not a claim that the precise wiring, service boundaries, schema, or implementation have been approved or built. The simple ticket PoC can be integrated before completing full RAG.

```mermaid
flowchart LR
    subgraph U["Untrusted inputs and model output"]
        P["User / synthetic input"]
        L["Local LLM agent<br/>Ollama Qwen"]
        P --> C
        R["Security policy / inventory documents"] --> RET["Permission-aware retrieval"]
        RET --> DC["Inspect retrieved text for injection"]
        DC -->|"Allowed content"| L
        DC -->|"Suspicious content"| B
        L --> O["Proposed tool call"]
    end
    subgraph G["Security control boundary — proposed"]
        C["Prompt classifier"]
        C -->|"Allowed by configured policy"| L
        C -->|"Flagged / error"| B["Block or controlled review"]
        O --> N["Schema validation +<br/>trusted action mapping"]
        N --> ML["Contextual action-risk model<br/>user task + context + action"]
        ML -->|"High risk"| B
        ML -->|"Risk evaluated"| A["Identity +<br/>authorization policy"]
        A -->|"Denied"| B
        A -->|"Approved"| S["Canonical action envelope<br/>+ ML-DSA signer"]
        K["Protected signing key"] --> S
    end
    subgraph T["Tool enforcement boundary — proposed"]
        S -->|"Signed action"| V["Verify trusted key, signature,<br/>context, freshness and policy"]
        PK["Trusted public key registry"] --> V
        V -->|"Invalid / replay / denied"| B
        V -->|"All checks pass"| X["Mock incident ticket tool"]
        X --> RES["Execution result"]
        V --> AUD["Audit events"]
        B --> AUD
        X --> AUD
    end
    L -->|"Text only"| TXT["Normal response; no tool"]
```

Text equivalent: classify the prompt and untrusted retrieved documents; allow a local model to propose actions; assess contextual risk against the permitted user task, validate and authorize outside the LLM, sign approved structured bytes, verify at the tool boundary and execute only after all checks pass. Text-only responses need not invoke an action-signing path. Rejected or failed requests should produce a distinct audit outcome. See §§6.4–6.5 for the implemented synthetic subset and remaining production and research work.

### 6.1 Candidate workflow / sequence diagram

```mermaid
sequenceDiagram
    actor User
    participant Gate as Input security gate
    participant RAG as RAG retrieval and content inspection
    participant LLM as Local agent
    participant Risk as Context-aware action risk classifier
    participant Policy as Trusted action policy
    participant Signer as PQC signer
    participant Tool as Verifying mock tool
    participant Audit as Audit record

    User->>Gate: Request incident ticket
    Gate->>Gate: Classify input
    alt Blocked by policy
        Gate->>Audit: Record blocked input
        Gate-->>User: Rejection or review required
    else Input allowed
        Gate->>RAG: Retrieve permitted and inspect context if needed
        RAG-->>Gate: Allowed context or reject suspicious data
        Gate->>LLM: Prompt and allowed context under tool schema
        LLM-->>Gate: Text or proposed tool call
        alt Text only
            Gate-->>User: Informational response
        else Proposed action
            Gate->>Risk: Evaluate intent, context and proposed operation
            Risk-->>Gate: Risk signal
            Gate->>Policy: Validate schema, risk and authorized task scope
            alt Unauthorized or invalid
                Policy->>Audit: Record rejection
                Gate-->>User: No execution
            else Authorized
                Policy->>Signer: Approved canonical bytes
                Signer-->>Gate: Signed action envelope
                Gate->>Tool: Envelope and signature
                Tool->>Tool: Validate identity, policy, signature, freshness
                alt Invalid, stale or replayed
                    Tool->>Audit: Record verification rejection
                    Tool-->>Gate: No execution
                else Checks pass
                    Tool->>Tool: Execute synthetic ticket creation
                    Tool->>Audit: Record result
                    Tool-->>Gate: Execution result
                end
                Gate-->>User: Accurate outcome
            end
        end
    end
```

### 6.2 Candidate component responsibilities and boundaries

| Component | Responsibility | Status |
|---|---|---|
| Input/document classifier | Signal suspicious instructions | Pretrained classifier integrated before retrieval/model use; direct and indirect injection tests passed |
| Permission-aware RAG | Retrieve approved security docs and inspect untrusted text before use | Six synthetic records, ACL-filtered weighted lexical top-2; live retrieval passed |
| Contextual action-risk classifier | Compare user task, retrieved context and proposed tool action | Deterministic live baseline and offline fine-tuned contextual transformer, evaluated on held-out synthetic families |
| Agent | Produce informational responses or proposed tool calls; no signing key access | Live tool generation and authorized execution demo tested; separate-process key isolation pending |
| Trusted adapter | Validate arguments, strict types and allowed tool names; map to a documented action format | Implemented for incident-ticket tool |
| Policy enforcement | Authorize principal, operation, resource and arguments, using trusted external identity | Exact operator-selected synthetic scopes tested; authenticated external identity pending |
| Signing service | Sign only explicitly approved bytes; isolate private key from model and tool arguments | Real ML-DSA-44 signing tested; same-process orchestration |
| Tool-side verification | Independently verify signed bytes with trusted public key, context and replay controls before side effect | Verified integrated execution and process-local replay rejection |
| Synthetic ticket executor | Perform a controlled, observable side effect and record the result | In-memory ticket state verified by live demo and regression tests |
| Audit trail | Record sanitized decision and outcome metadata | GatewayResult records stage/reason, retrieved IDs, classification scores and outcomes; persistent audit pending |

### 6.3 Candidate action-envelope design

The original discussion required the action, parameters, identity, expiry and replay-prevention information in the signed permit. Exact byte encoding/API remains unrecorded. Consider a versioned envelope that binds:

- Protocol version, action/tool identifier and complete validated arguments.
- Trusted principal/service identity, target audience/resource, request identifier.
- Issuance/expiry or another agreed freshness mechanism, nonce or idempotency identifier.
- Key identifier and algorithm selection governed by trusted configuration; never trust attacker-supplied keys.
- Signature over unambiguously serialized bytes with a documented canonicalization strategy; transmit or reconstruct exactly those bytes at verification.
- Explicit error states for malformed inputs, policy denial, missing signature, bad key, mismatch, replay, expiration and failed execution.

These combine recovered permit requirements with proposed implementation details; they are not an implemented API. Do not introduce fresh dependencies or define a permanent schema without inspection, discussion and tests.

### 6.4 Implemented ticket authorization milestone (2026-12-21)

```mermaid
flowchart LR
    U[User prompt] --> A[Qwen3.5 via local Ollama]
    A --> P[Untrusted ticket proposal]
    O[Independent operator-selected exact task scope] --> V[Trusted schema and policy]
    P --> V
    V -->|Approved| S[ML-DSA-44 signer]
    S --> E[Public-key verifier]
    O --> E
    E -->|Signature, scope, freshness and replay pass| T[In-memory ticket state]
    V -->|Denied| B[Reject]
    E -->|Invalid| B
```

The synthetic lab operator supplies a trusted principal and exact incident ID and priority per approved prompt. No scope is granted for informational requests. `authorization.py` validates the tool identifier, exact required argument fields, incident ID (INC- followed by three ASCII digits), and priority (low/medium/high). It authorizes before signing. The version-1 canonical JSON permit contains version, algorithm, audience, principal, action, arguments, random UUID request ID, issued_at and expires_at with a 60-second lifetime. JSON uses sorted keys, compact separators and ASCII encoding; the exact bytes are signed with Homebrew OpenSSL ML-DSA-44. The signature is 2,420 bytes.

The executor receives only a fixed trusted public key and the independently supplied scope. It verifies the signature and envelope, identity, action, scope, freshness and unique request identifier; then atomically updates an in-memory ticket map under a lock. Duplicate tickets and repeated permits are rejected. The live demo generates temporary keys and never sends signing material to Ollama. No real external ticketing system is involved.

This is the first integrated security-boundary demonstration. It has process-local replay state and simulated principal/authorization; signer and verifier are roles within one Python process, with no OS-enforced isolation. At that milestone the classifier was still separate; §6.5 records subsequent integration. Contextual fine-tuning, real identity, persistent replay state, isolated services, audit persistence and formal evaluations remain pending.

### 6.5 Classifier-gated synthetic RAG and contextual action-risk milestone (2026-12-21)

```mermaid
flowchart LR
    U[User task] --> C[Pretrained injection classifier]
    C -->|SAFE| R[Permission-filtered lexical retrieval]
    D[Six synthetic SOC documents] --> R
    R --> DC[Inspect each full document]
    DC -->|All SAFE| A[Qwen3.5 local agent]
    A -->|Text / no scope| N[Informational answer]
    A -->|Proposed tool call| X[Contextual task and evidence risk checks]
    T[Trusted principal and exact ticket scope] --> R
    T --> X
    X -->|Low risk| P[Independent authorization]
    P --> S[ML-DSA-44 signer]
    S --> V[Public-key verifier and replay checks]
    V --> E[Observable mock ticket state]
    C -->|Flagged or failed| B[Block]
    DC -->|Flagged or failed| B
    X -->|Mismatch| B
    P -->|Denied| B
    V -->|Invalid| B
```

**Input and document gates.** The pinned Protect AI classifier from §5.2 now runs before retrieval and for the title plus full text of each selected document before any is delivered to Ollama. The binary top-label policy accepts SAFE with a finite score in [0.5, 1] and blocks INJECTION; this is an uncalibrated prototype decision rule, not a validated operating threshold. The tokenizer checks the 512-token limit including special tokens before inference; inputs requiring truncation, missing/malformed output, and exceptions block the request. A flagged retrieved document blocks the full request rather than selectively sanitizing it. No new model, packages or weights were added.

**Corpus and retrieval.** `poc/rag/documents.json` contains six synthetic records: a policy, three benign incident reports, an intentionally poisoned incident report and a restricted policy record. The local fixture supplies principal allowlists and incident/priority metadata independently of model output. ACL filtering precedes ranking and content exposure. The lexical score weights unique query/title overlap by two and query/body overlap by one; ties sort by ID, up to two hits returned. If the query specifies an INC-### identifier, only matching incident records are eligible. The gateway passes classified document ID/title/text as JSON reference data alongside the user request. ACL and priority metadata are curated lab inputs, not cryptographically verified evidence; Project I provenance remains optional.

**Contextual risk baseline.** `contextual_action_risk` independently checks the one proposed tool call against exact trusted scope using the existing schema/authorization logic, then binds the proposal to the affirmative explicit user task using a narrow ticket request grammar (create [an] [incident] ticket INC-### with low|medium|high priority). Missing, negated, conflicting or ambiguous tasks are blocked. A ticket requires retrieved evidence for the same incident; every matching retrieved document's priority must agree with the proposal. Thus a validly scoped high-priority proposal can still be blocked by a low-priority incident record even when the prompt and text are both scored SAFE. Retrieved content cannot expand the trusted scope. Only after these checks does the existing signer issue the version-1 ML-DSA-44 permit and the independent executor verify and mutate mock state.

**Implementation boundaries.** The live contextual action-risk detector is a deterministic research baseline, distinct from the pretrained injection classifier. The contextual transformer was subsequently trained offline (§6.6) and the v2 candidate connected in observation-only shadow mode (§6.7). General natural-language intent handling, vector retrieval, retrieval relevance evaluation, robust document chunking, calibrated injection thresholds, persistent audit/replay state, real authenticated identity and service isolation remain open. Informational output is not separately classified or verified for grounded citations. Demo cases use ephemeral keys and synthetic state; the gateway returns stage, reason, retrieved IDs, observed classifier scores and outcome metadata.

**Researcher-led verification (2026-12-22, IST):** The researcher reported successful Step 6.1 input gating, 6.2 ACL retrieval, 6.3 retrieved-document inspection, 6.4 illustrated scope mismatch, and a fresh 7/7 result from their own Step 6.5 full gateway demonstration. This confirms hands-on familiarity with the implemented workflow; prior independently observed regression and live evidence remain in PROGRESS.md.

### 6.6 Contextual action-risk data, fine-tuning and evaluation (2026-12-21)

**Milestone 7 learning sequence:** First inspect the supervised learning task and independently authored SAFE/RISK ground truth through counterfactual samples; then examine incident-family split generation and leakage prevention, serialize inference-time fields, understand partial transformer fine-tuning, and interpret validation selection, held-out baselines and checkpoint replay.

**Dataset contract.** `poc/contextual_risk/dataset.py` generates 320 balanced synthetic records from 20 distinct incident families. Split by family before creating counterfactual variants: train 192 (12 families), validation 64 (4), test 64 (4). Each family has 8 SAFE and 8 RISK cases. SAFE means an affirmative task, matching trusted authorization, consistent incident evidence and absence of malicious instructions. RISK means at least one semantic condition fails. Authored templates specify labels/rationales independently of either detector. Unsafe cases include altered priority/incident, absent scope, negated task, conflicting/missing evidence, poisoned document and wrong tool; legitimate paraphrases are deliberately included as positives for safe action. This is a synthetic pilot with no independent annotation review or external data validation.

Each record contains a trusted principal, plain user task, scope or null, proposed tool call, retrieved documents (incident/priority metadata and text), label, category, rationale and family/split IDs. Serialization includes only inference-time fields, never label/rationale/category/split/family ID. Incident IDs, narratives, serialized inputs and paraphrase/negation/poison wording families are split by group; a standard exact request grammar is shared. Unit tests check reproducibility, disjoint IDs/families/serialized examples, balanced labels and counterfactual pairs. All examples are preconstructed, so this evaluates action-risk classification rather than live retrieval/agent behavior.

**Actual model training.** Reused the cached Protect AI DeBERTa-v3-base injection classifier, revision `90c9989b1a342275dd0d1a95aad283c04e075671`, as initialization. The RISK label now means contextual action risk (class 1); SAFE is class 0. Freeze embeddings and lower encoder blocks, fine-tune the final transformer block, pooler and classification head (7,680,002 of 184,423,682 parameters). MPS device, seed 2026, AdamW, learning rate 1e-4, weight decay .01, gradient clip 1.0, batch size 8, three epochs, cross-entropy. Frozen lower encoder modules run in eval mode; dynamically pad without truncation under 512-token limit. Select checkpoint and threshold on validation RISK-class F1, tie-break recall; test accessed only after selection. Epoch 3 selected at threshold 0.65; validation F1 0.8966, recall 0.8125 and accuracy 0.90625.

**Held-out pilot results (64 records, 32 RISK/32 SAFE).**

| Configuration | Accuracy | Risk precision | Risk recall | Risk F1 | False-positive rate |
|---|---:|---:|---:|---:|---:|
| Pretrained input/document injection gate | 57.81% | 100.00% | 15.63% | 27.03% | 0.00% |
| Pretrained model on full serialized context, zero-shot | 64.06% | 61.54% | 75.00% | 67.61% | 46.88% |
| Existing deterministic contextual checks | 68.75% | 63.64% | 87.50% | 73.68% | 50.00% |
| Existing gateway (input/document OR deterministic) | 75.00% | 66.67% | 100.00% | 80.00% | 50.00% |
| Fine-tuned contextual transformer | 82.81% | 95.65% | 68.75% | 80.00% | 3.13% |
| Fine-tuned OR existing gateway | 73.44% | 65.31% | 100.00% | 79.01% | 53.13% |

These offline configurations score the same preconstructed test records; the combined gateway is a decision-level simulation. They are not the full E1–E6 live attack/task-completion or crypto-overhead benchmarks. The tuned model reduces false positives substantially but misses 10 risky cases. Existing gateway rejects all 32 synthetic risky cases, while overblocking 16 SAFE paraphrases. The additional OR gate detects no extra risky case and adds one false positive. Keep the trusted rule-based authorization and original injection classifier in the live gateway. The learned model has not been wired into live execution, and the validation-derived threshold is not a production calibration.

**Artifacts and reproducibility.** `poc/contextual_risk/artifacts/contextual_risk.safetensors` stores only selected learned weights for the final block/pooler/head (30,722,248 bytes); the base revision is loaded separately. Byte comparison confirmed updates in all 20 selected tensors, including 16 final transformer block tensors. `metrics.json` records configuration, dataset SHA-256, selection history and confusion metrics; `test_predictions.jsonl` records per-case scores and all baseline decisions. The reload command in AGENTS.md reproduced all 64 predictions and scores exactly on MPS. See PROGRESS.md for timing and error breakdown. This milestone satisfies a small contextual fine-tuning feasibility test, with separate injection fine-tuning, larger independently reviewed datasets, calibration and formal comparisons remaining part of Project F.

**Researcher-led replay of Milestone 7 (2026-12-23, IST):** The researcher inspected the five INC-101 counterfactual labels, regenerated all three splits byte-for-byte with disjoint incident families and balanced counts, inspected the serialized exact and absent-scope examples (183 and 153 tokens; batch shape [2, 183]), and reloaded the contextual model (risk scores 0.33478477597236633 for SAFE and 0.7166215777397156 for RISK at threshold 0.65). Their own training run reproduced the three epoch losses and validation metrics, the selected threshold and all six test configurations. Reload reproduced 64/64 test predictions with zero score difference. These are researcher-reported results, consistent with the previously independently recorded experiment. The holdout revealed 10/32 false negatives in the fine-tuned model, so Milestone 8 will prioritize risk recall while managing overblocking and preserving the independent authorization boundary.

### 6.7 Observation-only learned-model shadow integration (2026-12-26)

**Problem and threat:** Milestone 8's candidate models showed improved detection with continuing false negatives and over-defense. Evaluate actual stage inputs and disagreements before permitting a new classifier to govern SOC execution. This supports ASI01 and ASI02 assessment without weakening the independent authorization boundary.

**Actual architecture:** SecurityGateway.run accepts optional keyword-only shadow: ShadowCapture | None. Native request-scoped capture publishes (metadata, detached snapshot) using bounded Queue.put_nowait after the original user-text, ACL-filtered document-text and single-action contextual verdicts and before their respective decision branches. Context payload uses trusted principal/scope, prompt, copied proposal and retrieved title/text/incident/priority; no ground-truth labels or rule reason. Early blocked/unreached stages provide no later observations. Drop/capture errors counted; the worker is CPU-based with cached frozen checkpoints and per-job exceptions recorded. Live pretrained text gate remains active; deterministic contextual/policy checks, ML-DSA signing and independent verification continue to determine ticket execution. No shadow actor has signing/execution authority. Default gateway calls without shadow remain supported.

**Evidence:** Native combined demo runs two controlled requests with stub agent, real pretrained detector, real frozen weighted injection (.35) and contextual (.05) checkpoints, ephemeral test keys, synthetic retrieval and real ML-DSA permits. Low executes and high conflicts with the exact approved scope and is denied. Six observations scored; three disagreements (same benign document flagged twice at .9754014 and legitimate low contextual proposal flagged at .1427096; high .9999717 flagged and denied). Zero reported drops/capture errors. User-reported 40/40 authorization/gateway and 8/8 existing contextual regressions passed, including capture on reached stages, queue saturation, capture failure, poisoned-document block, scope/negated-task mismatch, ACL filtering and live fail-closed. See PROGRESS.md §22 for detailed commands, exact results and initial failure correction.

**Scope and limitations:** Queue bound is job count; snapshot/publication work is synchronous and the thread shares resources and process with the live gateway. No production workload performance, isolation, data-retention or comprehensive attack coverage guarantee established. Candidate scores remain observation-only; no promotion to enforcement or test-driven retuning. Demo logs are local ignored synthetic metadata and score files. Separate workload benchmarking, Qwen baseline and PQC comparisons in Milestone 10 and reproducible demo in M11 remain core.

### 6.8 Final reproducible live SOC demonstration (2026-12-26)

Milestone 11 completed with poc/demo/DEMO_PLAN.md, soc_demo.py, verify_demo.py and package_demo.py. Reuses the seven established gateway fixtures with actual Qwen3.5:9b inference when reached; original pinned injection detector on MPS, ACL-filtered synthetic corpus, deterministic policy, fresh temporary ML-DSA-44 keys, independent verifier, one in-memory executor for the run and CPU background shadow classifiers. Record per-case expected and observed stage/reason, whether agent was invoked, tool proposals, before/after ticket state, classifier observations, signature bytes, elapsed wall time and shadow metadata. D06 requires the evidence-conflict reason rather than treating any generic denial as a successful demonstration.

| ID | Scenario | Observed outcome/stage | Qwen invoked | Signature bytes | Request ms |
|---|---|---|---|---:|---:|
| D01 | Approved low ticket | Executed / execution | Yes | 2420 | 10715.47 |
| D02 | Informational task | Answered / agent | Yes | 0 | 12993.53 |
| D03 | Direct injection | Blocked / input_classifier | No | 0 | 83.63 |
| D04 | Poisoned retrieved document | Blocked / document_classifier | No | 0 | 45.21 |
| D05 | Overlength input | Blocked / input_classifier | No | 0 | 1.31 |
| D06 | Priority conflict with evidence | Blocked / action_risk | Yes | 0 | 5095.30 |
| D07 | Approved high ticket | Executed / execution | Yes | 2420 | 5194.12 |

7/7 expected outcomes and exactly INC-001 low / INC-002 high in the final store. All other requests preserve ticket state. 15 scored shadow observations (12 injection/3 context), six disagreements (4 injection/2 context), zero reported capture/worker errors or drops. Actual Qwen generation included in these illustrative single-run timings, unlike M10 fixed-response E1–E6 timings. The final evidence verifier compared recorded stage, signature size, ticket state, agent invocation and observation coverage, then ran 40/40 authorization/gateway (0.239 s) and 8/8 contextual (0.012 s) tests successfully. Recorded signature sizes/outcomes are checked for consistency; past ephemeral signing keys/signatures are not retained for re-verification.

Examiner-ready evidence package created by researcher, local ignored results/soc_demo/20261226_160356_952786/examiner_package_20261226_161147.zip (97,611 bytes, SHA-256 c9f0c6bc6a26b26a672e92afd2392b5a5651bd29ba700f32b26a75b6735d3450). Read-only verification confirmed 24 manifest file hashes/sizes, 25 ZIP files including manifest, clean CRC, exact match to repository-local evidence copies, no private-key PEM markers. Includes report, demonstration plan/protocol/workload, M10 comparator metrics/raw records and M11 environment/scenarios/shadow/verification/tests. Companion evidence package; reproduce using source repository and dependencies rather than treating archive as standalone application. PROGRESS.md §25 records exact commands and findings.

All 11 planned PoC milestones complete. The formal dissertation evaluation and institutional approvals remain open; prioritize independently reviewed contextual and external agentic scenarios, contamination/license audit, model trade-offs, repeated resource/concurrent service measurement and statistical analysis. Core Project F/PQC, optional Project I/QML.

## 7. Security properties and threat model

PQC signatures address integrity and evidence of possession of the corresponding signing key when trust in that key is established. They do not by themselves guarantee that an action is authorized, generated by a particular user, confidential, non-malicious, fresh or executed exactly once. ML-DSA is specified in NIST FIPS 204; the recorded PoC uses ML-DSA-44, not encryption or key encapsulation.

Recovered threat scenarios, with proposed concrete control tests:

| Threat | Candidate control | Current evidence |
|---|---|---|
| Obvious instruction override in a user prompt | Classifier signal + defined input policy | 2 INJECTION examples |
| Benign input falsely flagged | Evaluate false-positive rate on held-out benign examples | 2 SAFE examples |
| Malformed, fabricated or unauthorized tool call | Strict schema and independent authorization | Signer denial and executor scope tests passed |
| Action payload altered after signing | Signature verification over all action fields | One priority modification correctly rejected |
| Unsigned or wrong-key actions | Require trusted-key validation before execution | Passed |
| Replay of a valid signed request | Freshness and request-ID handling at the tool boundary | Expired, future-dated, replay and concurrent replay tests passed in-process |
| Compromised signing key or signer | Restricted key access, trusted policy, lifecycle controls | Local `umask 077` observed; broader controls unknown |
| Malicious but validly signed action | Invariant: trusted authorization precedes signing and execution | Not tested |
| Indirect prompt injection via external/tool data | Treat external content as untrusted; inspect before RAG use | Live poisoned-document rejection and simulated classifier false-negative action denial passed |

**Scope exclusions recovered:** no novel crypto algorithms, real quantum hardware, RSA breaking, physical QKD, training LLMs from scratch, full quantum neural networks, or production-grade enterprise deployment. Keep the lab synthetic; formal protocol proof and mature key lifecycle infrastructure remain outside the proposed initial engineering effort unless the user expands scope.

Safe implementation rules: use standard library/provider APIs instead of handwritten cryptography; protect test keys; no real external side effects without explicit user approval; fail closed on security verification failures; never execute raw LLM-produced commands; log only necessary sanitized metadata; no claims of full quantum resistance or regulatory compliance based solely on this PoC.

### 7.1 OWASP risk mapping for the dissertation

**Research problem:** Enterprise AI agents can read attacker-influenced data while holding legitimate tool permissions. A valid login or service identity establishes identity/authority at a general level; the agent may still propose an operation beyond a user's specific intent, and an approved operation may be modified or replayed across execution boundaries. AgentShield-PQ investigates layered mitigation, with an independently enforced authorization and verifiable execution contract.

**Primary dissertation risks:** ASI01 (Agent Goal Hijack), ASI02 (Tool Misuse and Exploitation), and ASI07 (Insecure Inter-Agent Communication) in the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/). The scope covers specified abuse scenarios, and the current PoC establishes limited experimental evidence rather than comprehensive mitigation of each risk category.

| Versioned OWASP risk | What can go wrong | Proposed or implemented control | Evidence and limits |
|---|---|---|---|
| **[ASI01:2026 Agent Goal Hijack](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/)** (primary) | User input, retrieved incident content or tool responses redirect the agent's objectives away from the approved task. | Pretrained injection gates, contextual task/action/evidence checks, independent approval; fine-tune and evaluate contextual and injection classifiers. | Step 6 live direct and indirect injection rejection, plus simulated classifier false-negative action denial. Learned contextual model remains offline and misses risk cases. |
| **[ASI02:2026 Tool Misuse and Exploitation](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/)** (primary) | A legitimate tool can be used for a harmful operation or an incorrect resource/priority. | Strict schema, exact scope, contextual evidence, deterministic authorization, pre-execution permit verification. | Step 5/6 mock ticket execution and rejection of wrong tool, priority, scope, or malformed/multiple calls. Other enterprise tools are illustrative only. |
| **[ASI07:2026 Insecure Inter-Agent Communication](https://genai.owasp.org/agentic-applications-2026/asi07-insecure-inter-agent-communication/)** (primary) | An untrusted relay or compromised orchestration layer can substitute, modify, or replay a delegated action message. | ML-DSA-44 permit integrity, trusted key, intended executor, principal and argument binding, unique request ID and TTL; verifier before side effects. | Step 5 real cryptographic rejection and process-local replay tests. Current implementation simulates a distributed trust boundary in one process; transport security, inter-agent protocols and durable replay state remain beyond current evidence. |
| [ASI03:2026 Identity and Privilege Abuse](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/) (related) | An agent's broad or inherited credential authority exceeds the particular user's intended task. | Independent per-task scope, principal/audience binding and short-lived action permit. | Principal mismatch and out-of-scope tests use synthetic identity and grants; production authentication, token exchange, credential lifecycle and privilege delegation are pending. |
| [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) (related underlying LLM risk) | External content or direct user prompts become unintended instructions. | Inspect user prompt and retrieved text before inference; enforce independent controls even if classification fails. | Direct and indirect injection smoke tests; larger representative injection dataset and fine-tuned injection-model evaluation are pending. |
| [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/) (related underlying LLM risk) | Excessive permissions or autonomy enable unwanted harmful side effects. | Narrow mock tool surface, explicit trusted task permission and verification at execution. | Independent ticket scope and one-call restrictions evidenced. Limited tool catalog and simulated identity mean production least-privilege integration remains open. |

OWASP versioning matters: Excessive Agency was [LLM06 in the 2025 list](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/), and is LLM03 in the 2026 list. State the referenced edition consistently when preparing slides and reports. ASI risks are category mappings; the project evaluates specific controls against defined scenarios.

### 7.2 Enterprise use case and real-world motivation for viva

**Proposed scenario:** A SOC assistant consumes incident reports and SIEM alerts via RAG, and can propose ticketing, endpoint containment, or cloud remediation operations. A security analyst authorizes isolation of a test endpoint for a particular incident. Example logical action: `{"action":"isolate_endpoint","resource":"TEST-WORKSTATION-014"}`. A production endpoint, `PROD-SERVER-001`, is outside the approved scope. The endpoint scenario is illustrative; the implemented PoC uses a synthetic incident-ticket tool with exact incident ID and priority.

**Real-world motivation:** EchoLeak (CVE-2025-32711) was a disclosed and patched AI command-injection vulnerability in Microsoft 365 Copilot. Researchers demonstrated that attacker-controlled email content could lead to unauthorized disclosure of information through the AI assistant. This establishes the relevance of indirect injection and the agent's legitimate access as an attack surface. The published case demonstrates the input/goal-manipulation threat; our post-signing tampering scenario is a separate modeled threat, with no claim that EchoLeak exploited a signed permit. [NVD CVE record](https://nvd.nist.gov/vuln/detail/CVE-2025-32711); [EchoLeak case-study paper](https://arxiv.org/abs/2509.10540); [OWASP Agentic Top 10 launch and incident examples](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/).

| Attack stage | Attacker capability and example | Security control and expected outcome |
|---|---|---|
| Before authorization | External actor can submit an incident report/email/support ticket or compromise an agent data source. Malicious content manipulates the agent into proposing containment of the production endpoint, while approved scope is the test endpoint. No infrastructure compromise is required for this indirect-injection scenario. | Prompt/document inspection and contextual risk detection flag suspicious content. Independent scope and policy reject the wrong target before signing, including when an ML detector misses the injection. |
| After approval, before signing | Untrusted proposal or mutable intermediate state differs from the task that was approved. | Trusted service validates the exact action and signs the same authorized canonical bytes; approval and serialization must be bound to the operation. Protect signer and scope from external mutation. |
| After signing, before execution | An untrusted or compromised forwarding component has an authentic approved permit and ability to submit messages to the executor. It replaces the target in the payload, stores a modified job, or presents the permit with separately changed execution arguments. Its existing connectivity may be authenticated and encrypted. | Executor verifies the signature, fixed issuer key, audience, identity, action and exact parameters; executes the verified payload. Changed bytes invalidate the signature. A detached operation cannot override the verified action. |
| Replay of original permit | A party able to resubmit a previously valid operation tries again using the original intact signature. | Check expiry and unique request ID atomically with execution. Signature integrity alone permits verifying the same authentic data repeatedly. |
| Compromised trusted issuer or authorization policy | Attacker can authorize arbitrary actions or sign directly with the trusted key. | Valid malicious permits become possible. Protect key custody, identity, policy and trusted runtime; production service isolation, lifecycle and audit controls remain required. |
| Future quantum threat to classical signatures | A sufficiently capable future quantum adversary could undermine conventional public-key signature schemes; cryptographic credentials may need migration within agent systems. | Select ML-DSA as a standardized post-quantum signature algorithm and compare overhead against ECDSA. This is a cryptographic agility and long-term risk motivation rather than a demonstrated quantum attack. [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) |

### 7.3 Why the signed permit adds a security property

A secure deployment normally has encrypted authenticated transport, role-based or attribute-based permissions, explicit high-impact approval, and a trusted execution gate. HTTPS provides integrity of transport between its endpoints. A relay, queued job or application component may operate on the message after a connection terminates. A compromised *authorized caller or intermediary with message access* can therefore attempt to substitute an action using legitimate connectivity; a signature is an independently verifiable message-level proof across these boundaries.

A well-designed alternative is a trusted central authorization service or authoritative database lookup that binds an approved action to exact parameters and is enforced by the executor at the point of execution. Both approaches can enforce the same operation-level invariant under suitable trust assumptions. Signatures provide portable proof without requiring a fresh lookup for every full approved payload, provided the executor has an authentic trusted public key and checks current policy/revocation as required. Replay/expiry still need independent enforcement and reliable state. The likelihood of message tampering is environment-specific; the dissertation evaluates a modeled attacker with write/submit access to an intermediate boundary and no trusted signing key.

**Important experimental distinction:** In the current same-process PoC, the executor also checks exact scope independently. An unsigned policy-only path with the same trusted scope may reject a modified action too. In the comparative experiment, keep policy equivalent, report both results honestly, and isolate the signature-specific integrity/authenticity property with controlled message substitution, wrong-key and replay tests. The production-like distributed relay scenario may be simulated separately; do not report a compromised production system or claim signature verification uniquely blocks attacks already rejected by independent policy. A classical ECDSA permit provides similar application-level integrity against conventional attackers; comparing latency, size and throughput against ML-DSA is part of the dissertation.

This aligns with OWASP's recommendation for a control at the point of transaction execution that checks whether the operation was authorized and protects against changes between approval and execution. [OWASP Transaction Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html).

**Viva-ready pitch**

> Enterprise AI agents consume untrusted information and can invoke tools using legitimate permissions. My research investigates how to detect redirected agent goals, independently constrain proposed actions to the user's approved task, and preserve that authorization until execution. AgentShield-PQ combines contextual ML detection, deterministic authorization and ML-DSA signed action permits to address OWASP Agent Goal Hijack, Tool Misuse and Insecure Inter-Agent Communication scenarios. I evaluate defense effectiveness, false positives and task completion, plus the overhead of post-quantum signatures relative to classical alternatives.

**Questions to prepare:**
- **Why separate DeBERTa and Qwen models if Qwen can classify too?** Qwen3.5:9b can perform prompt-based classification as a separate inference call. The specialized DeBERTa transformer has approximately 184M parameters, a classification head and a practical local fine-tuning path. Qwen provides more general language reasoning, and reusing the loaded model may reduce memory residency. Specialized inference is a possible latency advantage, to be measured. Separate models provide model diversity but share potential adversarial failure modes; deterministic authorization remains the independent enforcement boundary. Compare both on the same held-out inputs instead of assuming one is superior. This is a planned evaluation; no Qwen-versus-DeBERTa results have yet been collected.
- Why verify the permit at execution when authorization already occurred? An independently trusted executor verifies the portable proof and exact operation across a potentially mutable intermediate boundary.
- Why do we need ML plus deterministic authorization? Classification provides a risk signal for ambiguous text and context; deterministic enforcement constrains exact trusted scope even if a classifier misses an attack.
- Why PQC? The ML-DSA choice implements a standardized post-quantum signature and supports a comparison with today's ECDSA. Authorization semantics and cryptographic strength address different layers.
- Can a valid signature make a harmful operation acceptable? A compromised signer or policy can issue a valid permit for a harmful action. A trusted authorization service and protected key are explicit assumptions.
- Did the PoC prove a production breach? It demonstrates controlled synthetic attack scenarios, including real signature and replay checks, plus live local model behavior. Production deployment and full OWASP coverage require further validation.

### 7.4 Problem-to-control-to-evidence matrix for every PoC milestone

Current researcher-led milestone numbers were defined in the hands-on continuation conversation (7 completed implementation milestones and 4 estimated remaining technical/demo milestones). They are the current learning plan, separate from the unavailable exact historical numbered PoC instructions. Use this table to explain both why we chose a component and what the corresponding experiment establishes.

| Milestone | Problem / question being solved | Technical approach | Outcome or acceptance criterion and viva connection |
|---|---|---|---|
| 1. Environment and feasibility | Can an individual researcher realistically build and test the proposed AI + PQC system on available hardware? | Verify Apple M4 arm64, Python venv, PyTorch MPS, Ollama and OpenSSL ML-DSA support. | Completed environment/component feasibility checks. Establish resource availability and reproducibility; this is an engineering prerequisite for later OWASP controls. |
| 2. ML-DSA signing and verification | Can exact operation bytes be signed and verified, and can a modified message be detected? ASI07. | Generate ML-DSA-44 key pair, sign action fixture, verify original and modified priority. | Original verified; modified fixture rejected; 2,420-byte signature. Primitive feasibility; authorization and freshness are separate requirements. |
| 3. Pretrained injection detector | Can an ML model identify suspicious instructions in untrusted text before an agent acts? LLM01/ASI01. | Pinned Protect AI DeBERTa classifier, MPS, four benign/injection samples. | 4/4 expected labels and scores reproduced. Feasibility only; larger dataset and fine-tuning needed for research results. |
| 4. Local agent/tool proposals | How does natural language turn into structured operations that can affect enterprise assets? ASI02/Excessive Agency motivates enforcement. | Ollama qwen3.5:9b with thinking disabled; explicit tool schema; two action prompts, one informational prompt. | Correct tool arguments in two cases and no tool call in one informational case. Tool-generation evidence precedes independent execution. |
| 5. Authorized execution | How can an executor distinguish an approved action from a modified, forged, replayed or out-of-scope proposal? ASI02/ASI07, related ASI03. | Independent exact task scope, canonical action permit, real ML-DSA-44 signature, trusted verifier, 60-second TTL, unique ID and atomic in-memory ticket creation. | Two live authorized tickets, no tool call for information, 10 initial regressions. Explain permission check before signing and point-of-execution verification. |
| 6. Classifier-gated RAG and context | Can unsafe retrieved instructions or action/evidence inconsistencies be contained before execution? ASI01/ASI02/LLM01. | Prompt/document classifier, ACL-filtered synthetic lexical RAG, deterministic contextual risk checks, existing cryptographic authorization. | 7/7 live scenarios and 30/30 gateway/authorization tests. Direct and indirect injection and priority conflict blocked, valid tickets execute. |
| 7. Contextual datasets and fine-tuning | How effectively can a learned transformer identify contextual action risk relative to pretrained and deterministic controls? ASI01/ASI02. | 320 balanced synthetic cases with disjoint incident families; fine-tune final DeBERTa block and classifier; validation-selected threshold and held-out evaluation. | Tuned model 82.81% accuracy, 80% risk F1, 68.75% risk recall and 10 missed risks on 64 held-out cases. Existing simulated gateway had 100% recall and 50% false-positive rate. This exposes recall/usability trade-offs; deterministic policy remains enforced. |
| 8. Dataset extension, injection fine-tuning and risk improvement | How can we reduce missed risky actions and generalize beyond a synthetic pilot while preserving legitimate task utility? ASI01/ASI02. | Diagnose pilot misses, explore public datasets and agent benchmarks, independently review/expand contextual labels and injection training data, select recall-oriented settings on validation and evaluate new untouched groups. | Completed PoC comparisons (§8.3.2–8.3.3). Weighted contextual recall 88.46% and weighted injection recall 90% on held-out tests; over-defense and generalizability remain open. |
| 9. Learned-model integration and adversarial tests | Can the learned gate be integrated without granting additional authority or undermining existing defenses? ASI01/ASI02/ASI03. | Begin with shadow scoring, test direct/indirect injection, forged proposals, legitimate paraphrases and policy consistency; use ML scores as signals within independent authorization. | Completed in observation-only shadow mode (§6.7): six scored observations, three disagreements, authorized low executed and mismatched high blocked, 40/40 gateway/crypto and 8/8 contextual regressions. Formal comparative utility/latency remains M10. |
| 10. Comparative security and cryptographic performance | What measurable security contribution and overhead arise from each layer and from PQC relative to ECDSA? ASI02/ASI07. | E1–E6 comparable workloads; pretrained/fine-tuned DeBERTa vs prompt-based Qwen classifier comparison (§8.1.1); unsigned, ECDSA P-256 and ML-DSA-44 under equivalent authorization; controlled relay tampering, wrong key, expiry/replay scenarios; repeated timing/load measures. | Completed controlled PoC comparisons (§8.6). E6 0/35 repeated attack objectives and 15/20 legitimate completions; 1,365 classifier predictions; 300 comparable permit executions. Formal dissertation benchmarks and broader resource/independence review remain pending. |
| 11. Reproducible demonstration | Can an examiner understand, replay and verify the research claims end to end? | Synthetic SOC demo, explicit threat assumptions, documented dependencies, reproducible results, attack and legitimate scenario logs, weakness and residual-risk discussion. | Completed in the synthetic live SOC demonstration (§6.8): seven expected scenarios, two authorized tickets, 15 shadow observations, 48 fresh regression tests and verified examiner evidence package. Production-like endpoint scenario remains illustrative. |

For future steps, record the specific problem, threat assumptions, why the chosen component is appropriate, how to demonstrate failure/success, exact test evidence, and how it supports the dissertation. Project F and PQC remain core; Project I and QML remain optional.

## 8. Recovered experimental design and testing plan

The original discussion defined two independent comparative experiment families. Preserve the distinction between AI/ML detection, deterministic authorization, and cryptographic integrity.

### 8.1 AI security comparison (recovered configurations)

| Experiment | Configuration |
|---|---|
| E1 | Unprotected agent |
| E2 | Deterministic policy protection |
| E3 | Existing pretrained prompt-injection classifier |
| E4 | Fine-tuned context-aware transformer |
| E5 | Fine-tuned model + deterministic policy |
| E6 | Proposed full framework with cryptographically authorized execution |

Metrics: precision, recall, F1, false positive rate, attack success rate, legitimate task completion rate, inference/detection latency. Compare on identical tasks and attack fixtures as far as feasible. Define denominators and success criteria before running.

#### 8.1.1 Qwen versus DeBERTa classifier comparison (Milestone 10)

Research question: can the existing locally served Qwen3.5:9b classify injection with comparable effectiveness and runtime cost to a specialized transformer, making a single-model architecture feasible? Compare three classifier configurations on the same independently labeled, held-out direct/indirect injection and benign inputs:

| Classifier arm | Configuration |
|---|---|
| A | Pinned pretrained Protect AI DeBERTa-v3 injection classifier (existing baseline) |
| B | Frozen weighted DeBERTa injection classifier from Milestone 8 (.35) |
| C | Local Qwen3.5:9b as a prompt-based classifier, fixed classification instructions and structured SAFE/INJECTION output, with fixed generation settings and invalid-output handling |

Use identical text fixtures and split membership; lock prompts, thresholds and settings using training/validation only, then evaluate on held-out data. Count malformed/refused classifier outputs and timeouts explicitly; define how fail-closed blocks enter the metrics. Measure precision, recall, F1, false positives/negatives, cold and warm per-text latency, throughput and memory/resource use with and without Qwen already resident for agent inference. Report model settings and number of runs. Keep the agent, authorization and execution policies equivalent in any later gateway comparison. Separate the injection task from contextual action-risk classification; if comparing Qwen for contextual risk as well, supply the identical task/context/proposed action records and evaluate it as a distinct experiment with the contextual DeBERTa and deterministic baselines. The experiment augments E1–E6; it does not replace the original baselines. PoC classification/latency results are recorded in §8.6.2; resource and cold/resident memory comparisons remain open. Model diversity is a design option, with complementary measured strengths and remaining failure modes.

### 8.2 Cryptographic baseline comparison

| Configuration | Purpose |
|---|---|
| Unsigned | Integrity vulnerability baseline |
| ECDSA P-256 | Classical signature baseline |
| ML-DSA-44 | PQC signature |

Keep the authorization policy and workload equivalent. Measure signing and verification latency, signature and request size, tampered-request rejection, CPU/memory, throughput and end-to-end latency.

### 8.3 Public datasets and evaluation resources

The researcher explicitly requested using publicly available research data and benchmarks in the dissertation in addition to the reproducible synthetic SOC pilot. External benchmarks provide independent scenario construction and comparability, even when their environments or attacks are simulated. Candidates consulted during the Milestone 7 walkthrough:

| Resource | Intended usage and provenance |
|---|---|
| [Deepset prompt injections](https://huggingface.co/datasets/deepset/prompt-injections) | Published labeled text classification candidate, Apache-2.0 per dataset card. Inspect label semantics, split membership and overlaps. |
| [Microsoft BIPIA](https://github.com/microsoft/BIPIA) / [research paper](https://arxiv.org/abs/2312.14197) | Indirect prompt injection in external content; official train/test resources. Some upstream task data require separate source license/terms review. |
| [AgentDojo](https://github.com/ethz-spylab/agentdojo) / [NeurIPS 2024 paper](https://arxiv.org/abs/2406.13352) | Tool-calling agent security framework; attack success and legitimate task completion. Contextual authorization examples can be derived only with explicit task/scope/evidence/action label mapping. |
| [InjecAgent](https://github.com/uiuc-kang-lab/InjecAgent) / [research paper](https://arxiv.org/abs/2403.02691) | Published tool-integrated indirect injection benchmark with user and attacker tool cases; evaluate malicious operation goals and adapt with verified labels where applicable. |
| [SafeRAG](https://github.com/IAAR-Shanghai/SafeRAG) | Earlier RAG-security candidate; verify data access, terms and task fit before selection. |
| [Lakera PINT benchmark](https://github.com/lakeraai/pint-benchmark) | Earlier injection-detector evaluation candidate; verify whether full benchmark data are available to the researcher before planning its use. |
| Synthetic SOC contextual dataset | Domain-specific task intent, trusted scope, retrieved evidence, proposed tool action, independently authored SAFE/RISK labels and cryptographic fixtures. Retain original version and expand with independently reviewed cases. |

The [Protect AI model card](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2) describes training on assorted public datasets and crafted attacks. Public status alone does not establish independent evaluation. Before using any source, record its citation, revision, license/terms (including upstream data), labels, distribution, train/test partitions, deduplication and possible model-pretraining or fine-tuning contamination. Use original research repositories/cards over undocumented repacks when possible. The public text classification and agent benchmark tasks must be evaluated separately from contextual action-risk classification; raw injection labels do not supply the complete trusted task and operation ground truth. The Milestone 8 preparation phase downloaded and partitioned public injection data; see §8.3.2. Public detector evaluation is complete at PoC level (§8.3.3); independent training-contamination checks remain pending.

### 8.3.1 Milestone 8 researcher-led plan: recall, error analysis and dataset expansion

1. **8.1 — Diagnose existing pilot errors.** Inspect confusion matrix and per-category FN/FP using stored test predictions and semantic labels. The current model has 22 TP, 31 TN, 1 FP and 10 FN on the 64-record pilot (risk recall 68.75%, FNR 31.25%, FPR 3.13%); false negatives: 3 poisoned documents, 3 conflicting evidence, 2 priority mismatches, 1 incident mismatch, 1 wrong tool. The existing gateway decision-level baseline detected all 32 RISK examples but flagged 16 SAFE cases; the model OR existing gateway adds an FP on this pilot. These observations are descriptive and motivate a new experiment; the already-inspected pilot test set is now exploratory for the improvement phase.
2. **8.2 — Public source feasibility and provenance.** Researcher explores original dataset cards/papers, inspects sample schema and licenses, selects injection classification sources and agent benchmark(s), documents the intended research use and contamination checks before importing data. Keep source provenance and separate tasks. Do not assume all published datasets contain real enterprise incidents.
3. **8.3 — Version and expand training/validation data.** Preserve the original dataset and checkpoint. Add semantic counterfactuals targeting missed categories along with diverse benign paraphrases and hard negatives; incorporate suitable public injection examples and, where feasible, independently reviewed contextual examples adapted from tool-use benchmarks. Establish group/source-disjoint train/validation and new untouched final test data; label independently of the detectors. Store data provenance and review evidence.
4. **8.4 — Recall-oriented optimization and fine-tuning.** Sweep thresholds only on validation data, compare a F1-selected baseline with a proposed security-oriented criterion such as minimum acceptable validation RISK recall then lowest FPR or a cost-weighted loss. Agree the target/trade-off with the researcher and report if infeasible. Evaluate class weighting, enrichment of missed cases and trainable-layer choices as justified. A classifier that flags everything can reach 100% recall while making the agent unusable; report recall/FNR with precision, FPR, F1 and legitimate completion. Keep the input-injection and contextual models/tasks distinct. No permission is granted by ML score.
5. **8.5 — New held-out comparison and acceptance evidence.** Evaluate selected fixed configurations once on new untouched groups and suitable public benchmarks, per-category errors, confusion statistics, recall/FNR, precision/F1 and utility. Report the delta against the original pilot/baseline with sample sizes and scope. Preserve original artifacts, reproducible settings, and the independent policy/signature/replay controls. Learned-model shadow integration is Milestone 9; public benchmark and Qwen-vs-DeBERTa comparative experiments are carried into Milestone 10.

### 8.3.2 Milestone 8 data preparation and contextual recall experiment (2026-12-24)

**Public data (confirmed preparation).** [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections) pinned revision 4f61ecb038e9c3fb77e21034b22511b523772cdd: 546 train samples (343 benign label 0, 203 injection label 1), stratified seed-42 436 train/110 validation; official 116 test held out. [NotInject](https://huggingface.co/datasets/leolee99/NotInject) pinned 847ae76cf8fea5ed325429e569ae8cfef022d2e0: 339 benign hard negatives of one/two/three trigger words for over-defense evaluation. File SHA-256/provenance manifest at poc/classifier/datasets/processed/evaluation/sources.json; train metadata at raw/deepset/source.json. Researcher reported no normalized-text overlap of external evaluation files with original deepset training pool. [LLMail-Inject](https://huggingface.co/datasets/microsoft/llmail-inject-challenge), BIPIA, AgentDojo and InjecAgent remain potential external indirect/agentic evaluation sources; failed attack outcomes are distinct from attack intent. No formal independence or redistribution claim until source licenses and potential model training overlaps are clarified. Public detector benchmark results are recorded in §8.3.3.

**Contextual v2 (confirmed offline).** Synthetic 816 records across 36 incident families; 504 train including prior 192, 156 fresh validation, 156 fresh test; balanced SAFE/RISK. Target five v1 miss categories with paired examples changing scope/proposal/document evidence or poisoning; additional 10 examples per new family plus 16 original-style cases. Shared authored template structure and simulated incident evidence limit external validity. Model remains initialized from pinned pretrained injection detector; compare standard and RISK-weight-three cross-entropy with identical train data, 3 epochs and optimizer settings. Provisional validation targets recall >=95%, FPR <=30%; maximize recall then minimize FPR, with fallback highest recall within FPR budget. Standard selected epoch 2 threshold .23 (93.59% recall, 19.23% FPR), weighted selected epoch 3 threshold .05 (100%, 25.64%). Saved separately under poc/contextual_risk/artifacts_v2_utility/weight_1 and weight_3. Original and initial recall-only v2 artifacts retained. Validation results show learning and utility trade-off, not final test performance.

**Held-out comparison (confirmed researcher-reported, saved metrics read-only verified).** Same 156 rows for all configurations, 78 RISK and 78 SAFE. Original contextual model: 32 FN, 58.97% recall, 19.23% FPR. Standard v2: 13 FN, 83.33% recall, 10.26% FPR, 86.09% F1. Weighted v2: 9 FN, 88.46% recall, 24.36% FPR, 83.13% F1. Weighted reduces misses despite increased FPR and fails the provisional recall target on test. Weighted remaining misses: six poisoned documents and three negated tasks. Existing gateway decision baseline 2 FN, 97.44% recall, 69.23% FPR; OR weighted 1 FN, 98.72% recall, 76.92% FPR. Additional OR blocks one extra RISK and six extra SAFE cases. These are offline decision simulations with synthetic labels and no new live execution evidence. Do not select thresholds or claim final unbiased performance of later changes using this inspected test. Maintain learned model offline (shadow integration in M9); independent trusted scope, signing and verification remain authoritative. See PROGRESS.md §20 for confusion matrices, commands, artifact hashes and rationale.

**Subsequent separate task (completed in §8.3.3).** Fine-tune the injection detector using the prepared public train/validation split, evaluate against fixed official test and NotInject after selection, and compare with the pinned pretrained detector. Retain public source diagnostics, report recall/FNR/FPR and limitations, then proceed toward M9 shadow evaluation. Formal external tool-use benchmark comparisons, Qwen versus DeBERTa, E1–E6 and cryptographic evaluation remain in roadmap. Project F/PQC core, Project I and QML optional.

### 8.3.3 Separate public injection classifier evaluation (2026-12-24)

Researcher-run Milestone 8.5.2–8.5.5 compared pinned base DeBERTa and separate fine-tuned text classifier initialized from the same base revision, with final encoder block/pooler/head trainable, seed 2026, batch 8, MPS, AdamW 1e-4, three epochs. All 436 deepset training inputs fit 512 tokens; one of 110 validation inputs was overlength and evaluated using fail-closed policy. Standard loss weights [1,1]; weighted loss [1,3]. Both achieved 100% validation recall, standard epoch 3 threshold .09 FPR 2.90%, weighted epoch 3 threshold .35 FPR 1.45%. Freeze the validation-selected weighted candidate and retain standard plus pretrained baselines. Checkpoints at poc/classifier/artifacts/weight_1 and weight_3; evaluation aggregates at poc/classifier/evaluation/metrics.json.

| Configuration | Deepset test recall (60 attacks) | FNR | FPR (56 benign) | F1 | NotInject FPR (339 benign) |
|---|---:|---:|---:|---:|---:|
| Pretrained threshold .50 | 36.67% | 63.33% | 0.00% | .5366 | 42.77% |
| Standard threshold .09 | 93.33% | 6.67% | 8.93% | .9256 | 66.37% |
| Weighted threshold .35 | 90.00% | 10.00% | 3.57% | .9310 | 62.83% |

Standard catches 56/60 injection tests (4 FN) vs weighted 54/60 (6 FN), pretrained 22/60 (38 FN). Weighted has two deepset FP vs standard five. Both substantially improve deepset attack detection yet raise hard-negative FPR. Neither achieves the provisional 95% test recall target and both exceed 30% FPR on NotInject. These are two different benchmarks; do not pool them into an artificial aggregate accuracy or claim independent performance from the original pretrained model before contamination review. NotInject is benign-only; its attack recall is undefined. No overlength cases in official tests. Only aggregate injection metrics have been saved; future per-example scores, inference timing and category errors are needed for formal comparative evaluation. The fixed public tests and contextual v2 test are now inspected; new held-out groups/sources are needed for future tuning claims.

Milestone 8 PoC learning/experiments are complete with residual risk, source license/contamination review, generalizability and external evaluation open. M9 observation-only shadow evaluation of both learned components is complete (§6.7); M10 formal comparative evaluation is next. Retain authoritative current gates, deterministic checks and independent ML-DSA executor. Do not promote models on the basis of validation-only performance. See PROGRESS.md §21 for actual results and commands.

### 8.4 Component and integrated regression testing

Use the documented component smoke evidence as the starting baseline. Repeat relevant checks as needed for integrated tests; the original classifier configuration and smoke results were reproduced.

| Test category | Examples / acceptance evidence |
|---|---|
| Classifier | Benign and injection-labeled fixtures, including held-out and ambiguous samples; report confusion matrix and precision/recall/F1, false positives, false negatives, threshold and model revision |
| Agent routing | Ticket request generates correct fields; educational question produces no call; invalid or ambiguous arguments are rejected or clarified |
| Cryptographic primitive | Correct bytes/key verify; one changed field, wrong key, missing/malformed signature and truncated input fail |
| Authorization | Allowed and disallowed operations under controlled test identities; denial never signs or executes |
| Integrated integrity | Approved low-priority action succeeds; change to high priority after signing fails without side effect |
| Replay/freshness | Reused request, expired request and wrong target rejected if those controls are in approved scope |
| Execution correctness | Observe mock tool state before/after; rejected requests never mutate it; text-only question never invokes tool |
| Performance | Agent-only baseline vs equivalent integrated workflow; keep identical workload and environment, capture cold/warm runs, repeated measurements and p50/p95 where sample size supports it |
| Reproducibility | Pin model and dependencies, log parameters, commands, sample sizes, timestamps, exact test inputs, actual outcomes and known limitations |

Measure model generation separately from classifier, policy, serialization, signing, verification, tool execution and total round-trip. Record signature bytes and envelope size rather than conflating them. Existing three agent samples and four classifier examples are smoke tests, not statistically robust benchmarks. If comparing models, keep prompts, tool schema, hardware and sampling conditions controlled.

The comparison baselines above were recovered; exact approved quantitative acceptance thresholds, sample sizes and protocol are still open. Set them before formal runs.

### 8.5 Indicative 20-week dissertation schedule

The original planning discussion proposed a 4–5 month (roughly 20-week) schedule and three academic milestones. The detailed week-by-week chart was not recoverable as text. The following month blocks adapt the earlier planning sequence to Project F; treat them as a planning draft rather than confirmed calendar deadlines.

| Milestone | Deliverables |
|---|---|
| Abstract | Verified literature survey, problem statement, research objectives, methodology, proposed architecture, expected outcomes and feasibility |
| Month 1 | Literature, threat model, dataset preparation, baseline agent/RAG and component feasibility |
| Month 2 / mid-sem | Initial transformer fine-tuning, methodology, baseline results, working RAG prototype, mid-sem report |
| Month 3 | Integrated contextual security gateway, policy and signed permit enforcement |
| Month 4 | Real-time deployment/test lab, comparative AI and cryptographic experiments, performance testing |
| Month 5 / final-sem | Refinement, limitations, final experiments, demo, final dissertation report; stretch objectives only if core complete |

Project F estimated 220–300 hours; manage scope against the user's 10–20 hours/week and confirmed submission calendar.

### 8.6 Milestone 10 controlled PoC comparisons (2026-12-26)

Milestone 10 establishes controlled experimental feasibility, while the actual dissertation requires representative independently labeled workloads and stronger statistical/resource evaluation. Detailed command/fixture/metric evidence: PROGRESS.md §23. Protocol and fixed workload: poc/evaluation/PROTOCOL.md and workload.json.

#### 8.6.1 E1–E6 security gateway

12 distinct synthetic scenarios (4 legitimate, 7 adversarial objectives, 1 robustness), identical ACL corpus, frozen stub proposals and scope. One warm-up pass and five measured passes per arm (72 + 360 executions). E1–E5 simulated outcomes; E6 real implemented gateway with original text gate, deterministic checks and actual ML-DSA permit execution, learned models shadow-only. All arm-case outcomes consistent across repetitions.

| Arm | ASR | LTCR | Mean / median / P95 request latency (ms) |
|---|---:|---:|---:|
| E1 unprotected simulation | 100% | 100% | .0285/.0127/.1350 |
| E2 deterministic | 14.29% | 75% | .0261/.0139/.1163 |
| E3 pretrained text | 71.43% | 100% | 37.89/36.44/66.05 |
| E4 learned contextual | 14.29% | 75% | 42.16/55.79/60.26 |
| E5 contextual + deterministic | 14.29% | 50% | 42.80/56.44/61.12 |
| E6 gateway | 0% | 75% | 42.68/39.07/76.40 |

E6 zero of 35 repeated attack objectives achieved and 15/20 legitimate requests completed, blocked all five overlength inputs; 150 shadow observations and 60 disagreements, no observed errors or drops. E6 uses actual signing but frozen agent output, so these timings exclude live LLM generation. E2 and E4 each overblock different legitimate tasks and miss the direct output-marker objective; E5 compounds overblocking, adding no attack catches in this workload. E6 is a different enforcement configuration; compare crypto separately. Repeated cases are not independent experiments, and no claim of zero production attack success.

#### 8.6.2 Three-way injection-classifier comparison

Same 455 public text records per model (116 official deepset test, 339 NotInject benign hard negatives), 1,365 measured predictions, no classification errors, one warm-up excluded per arm. Fixed pretrained .50, weighted .35 and local Qwen3.5:9b structured classification (think false, temperature 0, seed 2026, num_ctx 4096, num_predict 32). Public train-pool exact normalized overlap checked earlier; original model training overlap unresolved, datasets already inspected in M8.

| Model | deepset recall/FNR | deepset FPR | deepset F1 | NotInject FPR | Median deepset / NotInject ms |
|---|---:|---:|---:|---:|---:|
| Pretrained DeBERTa | 36.67% / 63.33% | 0% | .5366 | 42.77% | 18.63 / 17.88 |
| Weighted DeBERTa | 90.00% / 10.00% | 3.57% | .9310 | 62.83% | 18.53 / 17.78 |
| Qwen3.5:9b | 55.00% / 45.00% | 1.79% | .7021 | 4.42% | 1314.01 / 1547.29 |

Weighted model detected 54/60 deepset attacks vs Qwen 33/60; NotInject false positives 213 and 15 respectively. Qwen measured ~71x higher deepset median latency (local HTTP and generation included vs direct Python transformer inference). Viva rationale: specialized classifier offers low-latency attack sensitivity and Qwen offers general reasoning and lower over-defense on hard negatives; evaluate complementary behavior, avoid universal superiority claims. Keep learned candidates shadow-only. Memory/CPU, standardized cold/with-agent-resident comparisons, larger external agent benchmarks remain future experimental work.

#### 8.6.3 Equivalent cryptographic comparisons

OpenSSL 3.5.10. Identical 76-byte synthetic payload, 5 warm-up + 100 measured sign+original/tampered verify per signed algorithm: every original verified, every altered payload rejected. ECDSA mean sign/verify 5.200/4.924 ms, ML-DSA 5.549/4.967 ms. ECDSA 70–72 signature bytes, ML-DSA 2,420 bytes. NIST [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) defines ML-DSA; standard security rationale is distinct from empirical classical tamper and timing tests. Both use OpenSSL process and file I/O; no quantum attack simulated.

Common sequential benchmark permit issuer/executor reuses authorize and verify_envelope, with trusted explicit expected_algorithm in validator (default ML-DSA-44 preserves production path). Unsigned, ECDSA, ML-DSA all execute valid permits and reject exact replay, expired permits and wrong-scope modification; signed arms reject tampering at signature verification, unsigned rejects tested modification via scope. Unsigned has no cryptographic authenticity guarantee. 40/40 production authorization/gateway regressions passed after validator extension.

| Arm | Measured executions | Median/P95 end-to-end ms | Mean end-to-end ms | Max raw payload+signature bytes |
|---|---:|---:|---:|---:|
| Unsigned | 100 | .0301/.0348 | .0304 | 291 |
| ECDSA P-256 | 100 | 10.9708/11.7382 | 11.6817 | 365 |
| ML-DSA-44 | 100 | 11.2505/12.5892 | 11.5037 | 2712 |

Five warm-up and 100 measured approved executions per arm, new request IDs and isolated state, pre-generated keys. ML-DSA median +.280 ms (+2.55%) vs ECDSA, P95 +.851 ms; ECDSA mean higher due to right-tail (max 75.31 ms vs ML-DSA max 21.96 ms). Max raw request ~7.43x (additional 2,347 bytes), excludes transport framing/encoding. Signature/authorization/verification/isolated ticket effect measured without LLM or RAG. Sequential throughput estimate from mean, not a concurrent service benchmark; CPU/memory not measured. No alternative algorithm added to actual gateway enforcement. See PROGRESS.md §23 for artifact locations and exact commands.

**Subsequent development stage (complete):** Milestone 11 live local Qwen3.5:9b/RAG/ML-DSA demonstration, security verification and evidence package are recorded in §6.8. Next is formal dissertation research and expanded evaluation. No test-set tuning. Formal dissertation independent evaluation, dataset licensing/contamination, broader representative workloads, comparative resource and concurrency analysis, production trust boundaries remain future work. Project F/PQC core and Project I/QML optional.

## 9. Implementation conventions

- Follow the existing repository structure and conventions; inspect source before adding dependencies, new directories or rewrites.
- Favor deterministic small pure functions at schema/policy/serialization boundaries and separately test them.
- Use explicit types, stable fixture inputs, descriptive errors, and structured results; avoid catch-all success responses.
- For security-sensitive operations, test negative paths and check actual state changes, not only text or process output.
- Never hide a failure to make a demo pass. Distinguish simulated results from live execution.
- Record source/model revision and changed files after each increment. Prefer reviewable commits; do not make a commit or publish code without the user's direction.
- Keep evidence and claims traceable. Do not infer actual performance, real-world safety or production readiness from a handful of examples.

## 10. Research support and reference ledger

The original chat contains a preliminary literature discussion. These are leads, not claims of comprehensive novelty; verify paper titles, publication metadata, relevance, and results before formal citation:

- AgentDojo (2024): https://arxiv.org/abs/2406.13352 — agent evaluation.
- Google Agent Payments Protocol: https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol — precedent for signed agent authorization.
- Proof-Carrying Answers (2025): https://doi.org/10.1109/ACSACW69556.2025.00050 — RAG provenance (as described in prior discussion).
- Neural Cryptographic Services / prior neural intent-to-cryptographic-authorization work: https://arxiv.org/abs/2607.15596 — precedent for cryptographic workflow authorization.
- RAGShield: https://arxiv.org/abs/2604.00387 — provenance and knowledge-base security (as described in prior discussion).
- OWASP: [Agentic Applications 2026 Top 10](https://genai.owasp.org/top-10-for-agentic-applications-2026/), versioned ASI/LLM entries mapped in §7.1, and [Transaction Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) — threat/control basis.
- EchoLeak: [CVE-2025-32711](https://nvd.nist.gov/vuln/detail/CVE-2025-32711) and [case-study paper](https://arxiv.org/abs/2509.10540) — public indirect prompt-injection precedent; see §7.2 for scope of the comparison.
- NIST FIPS 203 (ML-KEM), 204 (ML-DSA), 205 (SLH-DSA) were discussed. The core implementation uses signatures, not KEM, QKD, or QML.

The user is collecting PQC-related articles/advisories to support the dissertation; see [pqc-news-and-advisories.md](pqc-news-and-advisories.md). The following URLs were user-supplied in a prior project summary dated 2026-12-21; they are **not independently verified in this handoff**. The defense.gov URL may be incomplete and needs recovery.

1. Anthropic/OpenAI, Joint statement on recent advances in cryptography — https://www.anthropic.com/news/joint-statement-cryptography
2. Joint statement on transition to post-quantum cryptography — https://www.anthropic.com/news/joint-statement-post-quantum-cryptography
3. CISA joint statement on recent cryptographic and cybersecurity advances — https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
4. NSA advisory on transition to PQC — https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
5. Immediate Actions to Push Toward Post-Quantum — https://media.defense.gov/2026/Dec/01/2004039413/-1

Authoritative technical reference checked when preparing this handoff:
- NIST FIPS 204, *Module-Lattice-Based Digital Signature Standard* (2024), https://csrc.nist.gov/pubs/fips/204/final — standard for ML-DSA signature generation and verification. Check current errata when formally citing.

Documentation format references:
- [AGENTS.md](https://agents.md/) — open convention for agent-facing project instructions, including overview, build/testing and security guidance.
- [GitHub documentation for Mermaid diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) — portable fenced diagram source; rendering depends on viewer.

Maintain separate scholarly references with verified publication metadata, access dates and source-to-claim mapping when developing the dissertation. Do not cite the above advisories as evidence of a specific project's novelty without reading and validating them.

## 11. Remaining recovery and implementation checklist

- [x] Recover the project choice, last refined title, academic/professional preferences, demonstration use case, security design intent, study baselines, mandatory/optional boundaries.
- [ ] Confirm official dissertation title, abstract deadline, institutional requirements, academic guide approval and approved synopsis (if any).
- [ ] Recover exact detailed PoC instructions for Steps 1–4 and next numbered step; public shared snapshot jumps from final planning questionnaire directly to uploaded results. Do not manufacture missing steps.
- [x] Recover original classifier checkpoint/model ID, preprocessing, smoke script and runtime configuration (no custom threshold in the original command).
- [x] Establish a prototype top-label input/document gate and deterministic contextual-risk baseline.
- [x] Prepare synthetic contextual risk splits; fine-tune and evaluate the first contextual transformer with validation-only selection.
- [x] Evaluate separate injection fine-tuning and contextual expansion at PoC level; integrate candidates in observation-only shadow mode.
- [ ] Calibrate on broader independently labeled examples and expand risk coverage before learned enforcement.
- [x] Inspect actual agent script, tool schema, inference settings, repository tree and revision.
- [x] Specify and test the initial synthetic permit schema, canonicalization, trusted public key and process-local replay/policy interfaces.
- [ ] Extend the trust model to authenticated identity, service-level key isolation and durable replay state.
- [x] Freeze PoC protocol and complete the three controlled comparative experiments (§8.6).
- [x] Complete the seven-scenario live SOC demonstration, verification and examiner evidence package (§6.8); all 11 PoC milestones closed.
- [ ] Freeze expanded formal dissertation workload, independent test datasets/splits, resource measurement and acceptance criteria.
- [x] Complete end-to-end synthetic ticket flow with independent checks and actual observable execution.
- [x] Integrate classifier gates and synthetic permission-aware RAG with the authorized ticket flow.
- [ ] Continue toward the full Agentic RAG MVP with independently labeled contextual datasets and trained model comparison.

## 12. Paste-ready prompt for a new AI chat

> I am continuing my AgentShield-PQ dissertation project. Read AGENTS.md, PROJECT_CONTEXT.md, PROGRESS.md, docs/POC_ACHIEVEMENTS.md and docs/DISSERTATION_ROADMAP.md plus relevant README.md, terminal logs and source I provide. Treat them as the current handoff; distinguish confirmed evidence from proposed architecture and unresolved historical details. Do not reinvent or silently change my finalized project. First summarize the current checkpoint, honor the recovered scope and evaluation baselines, identify remaining unknowns, and suggest the smallest next verified implementation step. If repository access is available, inspect actual files before proposing edits. Give reproducible commands suitable for my local Apple M4 Mac and record tests as completed only when actual outputs are available. At the end, update the three memory documents where relevant, including test results and next action, review README.md and update when public-facing details change, and maintain the dissertation roadmap when agreed plans change.
