# AgentShield-PQ — Proof of concept achievements

**Status: all 11 researcher-led PoC milestones completed and verified.**  
**Checkpoint:** December 26, 2026 (IST), the final demonstrator and evidence-packaging session.

This document is a chronological learning, implementation and viva reference. It consolidates the technical agenda, motivation, observed outcomes and residual limitations of all 11 milestones. The detailed command/output ledger remains in [PROGRESS.md](../PROGRESS.md); the research scope and architecture are in [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md). The [dissertation roadmap](DISSERTATION_ROADMAP.md) addresses the remaining research work. Milestones 1–4 reconstruct the observed early components from terminal evidence and the recovered original conversation; exact historical instructions and dates are unavailable. Milestones 5–11 follow the agreed researcher-led learning sequence.

## 1. What AgentShield-PQ achieved

AgentShield-PQ is a working local cybersecurity operations (SOC) assistant with controlled synthetic incident-ticket execution. The local Qwen agent can propose an action using retrieved evidence. The gateway classifies the user prompt and retrieved documentation, enforces retrieval permissions, and checks the proposed action against trusted task scope and reviewed incident evidence. A trusted issuer signs a canonical permit with ML-DSA-44 only after authorization; the independently checked executor verifies the exact signed bytes, expiry, principal, scope, and replay state before mutating the mock ticket store.

We also trained two separate DeBERTa-based security classifiers, integrated their frozen candidate checkpoints in observation-only shadow mode, and compared their detection, security/utility and cryptographic trade-offs. The actual enforcement path retains the pretrained injection gate, deterministic authorization and ML-DSA. Project F and PQC remain core; signed document provenance (Project I) and QML remain optional.

```mermaid
flowchart TD
    A[SOC user task] --> B[Pretrained text gate]
    B --> C[ACL-filtered RAG]
    C --> D[Document gate]
    D --> E[Local Qwen agent]
    E -->|Information only| F[Return response]
    E -->|Proposed operation| G[Deterministic contextual checks]
    H[Trusted principal and task scope] --> G
    G --> I[Independent authorization and ML-DSA signing]
    I --> J[Independent permit verification]
    H --> J
    J --> K[Mock ticket store]
    B -.-> L[Bounded shadow queue]
    D -.-> L
    G -.-> L
    L -.-> M[Frozen fine-tuned injection and contextual candidates]
    M --> N[Observation metadata]
```

The diagram illustrates functional role separation in the PoC. The signer and verifier currently run within the same trusted Python process, using separate key roles; service isolation and authenticated production identity remain dissertation work.

### Final evidence at a glance

| Evidence | Achieved |
|---|---|
| Live end-to-end demonstration | 7/7 expected scenarios; 4 live Qwen calls; exactly 2 approved tickets |
| Final fresh regressions | 40/40 gateway/authorization and 8/8 contextual dataset/metric tests |
| Expanded contextual data | 816 balanced synthetic action-risk records, grouped by incident family |
| Public injection data | 436 train, 110 validation, 455 evaluation texts |
| Shadow mode | Native bounded queue; final live demo 15 scored observations, 6 disagreements, zero reported errors/drops |
| E1–E6 comparison | 12 distinct scenarios, 360 measured requests, 72 warm-up requests |
| Classifier comparison | 455 texts per model, 1,365 predictions across three models |
| Cryptographic experiments | 200 measured signature trials; 300 measured authorized permit lifecycle executions |
| Evidence package | Markdown report, plans, logs, metrics, per-case observations; 24 manifest files plus manifest itself; ZIP verified |

## 2. All 11 milestones

### Milestone 1 — Environment and feasibility

**Agenda and problem.** Establish that the project is feasible on the researcher's existing hardware and toolchain. Avoid designing a research system that requires unavailable quantum hardware or large-model training resources.

**Activities.**

- Identified the Apple M4 arm64 Mac (16 GiB RAM), Python 3.13.5 virtual environment, Homebrew OpenSSL, Ollama and PyTorch environment.
- Checked whether the OpenSSL provider exposed ML-DSA-44, -65 and -87. Chose ML-DSA-44 for the PoC.
- Confirmed PyTorch MPS availability and a small tensor operation on the GPU; selected the existing local model workflow.
- Established repository structure and recorded reproducibility instructions and local-only artifacts.

**Outcome.** Local execution, transformer inference, partial fine-tuning and post-quantum signing became technically feasible. The researcher chose to skip repeating the environment walkthrough. Evidence: [PROGRESS.md](../PROGRESS.md) §3–4 and [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) §3.

**Viva point.** PQC algorithms run on classical hardware; using a post-quantum signature does not require a quantum computer. Hardware feasibility establishes reproducibility on this machine, not production scalability.

### Milestone 2 — ML-DSA-44 digital signatures

**Agenda and problem.** Demonstrate that an exact synthetic action can be signed by a trusted key owner and checked by a receiver, and that changing signed bytes invalidates verification (message integrity; ASI07 relevance).

**Activities.**

- Generated an ML-DSA-44 private/public key pair through Homebrew OpenSSL.
- Signed the original synthetic ticket action JSON.
- Verified the original using the public key; attempted verification of the modified priority with the original signature.
- Measured the signature length.

**Outcome.** Original verified, modified priority was rejected and the signature was 2,420 bytes. The original [crypto fixtures](../agentshield-pq/poc/crypto/) establish the cryptography primitive feasibility.

**Viva point and boundary.** A digital signature binds bytes to the signing key, subject to trusted-key assumptions. At this milestone there was no authorization, expiry or replay policy; the signature alone did not prove that the operation was permitted. The standalone test key was later removed from Git tracking and reachable history in the researcher-led cleanup; fresh ephemeral keys are used in subsequent demonstrations.

### Milestone 3 — Pretrained prompt-injection detection

**Agenda and problem.** Identify whether an available specialized transformer can classify potentially manipulative text before it is presented to an agent (ASI01/LLM01).

**Activities.**

- Loaded the Hugging Face Protect AI DeBERTa-v3-base prompt-injection-v2 classifier.
- Ran two benign and two injection examples and inspected labels, confidence scores and elapsed time.
- Later recovered and pinned revision 90c9989b1a342275dd0d1a95aad283c04e075671; reproduced the original four scores on MPS.
- Recorded the original top-label decision behavior, SAFE=0 and INJECTION=1.

**Outcome.** Four of four expected classifications reproduced. [classifier_smoke.py](../agentshield-pq/poc/classifier/classifier_smoke.py) provides the pinned offline smoke test. This was a four-input feasibility exercise; no general recall, precision, calibration or representative performance claim follows.

**Viva point.** Injection classification identifies untrusted instructions that may manipulate a model, while authorization requires knowledge of the intended operation and permissions.

### Milestone 4 — Local Qwen agent and structured tool calls

**Agenda and problem.** Establish that a local LLM can translate natural language into structured action proposals or an ordinary informational response; demonstrate why agent output becomes a security boundary (ASI02).

**Activities.**

- Used Ollama with Qwen3.5:9b and thinking disabled.
- Verified a direct explanatory response about authentication versus authorization.
- Defined the create_incident_ticket tool schema.
- Ran two approved-style ticket prompts (INC-001 low and INC-002 high) and an informational incident-response request; checked returned function names and exact arguments.

**Outcome.** Three of three expected routing behaviors; correct structured proposals for both tickets and no tool call for the informational prompt. Source: [test_agent.py](../agentshield-pq/poc/agent/test_agent.py) and PROGRESS §4 EXP-03/04.

**Viva point.** A tool proposal is untrusted model output. At this milestone, it was only a structured suggestion; the LLM did not execute the ticket or establish its authority.

### Milestone 5 — End-to-end independently authorized ML-DSA execution

**Agenda and problem.** A model may produce a plausible but unauthorized action, and a permitted action may be modified or replayed. Validate scope independently, then bind exact approved parameters to an authenticated permit and verify it at the execution point (ASI02/ASI07).

**Researcher-led learning agenda.**

| Step | Activity and lesson |
|---|---|
| 5.1 | Trusted task scope. The synthetic low-priority proposal was authorized; a high-priority proposal fell outside the precise approved grant. Approval is supplied by a trusted task process in the lab, independent of LLM output. |
| 5.2 | Canonical serialization and permit signing. Stable JSON bytes ensure signer and verifier agree on the exact message; the permit binds action, arguments, principal, audience, request ID, issue/expiry and algorithm. |
| 5.3 | Signature verification and tampering. A relay/intermediate boundary can modify a signed message; signed payload integrity detects changes. Original negative regression evidence supports the result; the researcher discussed the threat and viva rationale in depth. |
| 5.4 | Expiry and replay. A valid signature is insufficient if a permit is expired or already consumed. The 60-second freshness policy and unique request ID constrain reuse. |
| 5.5 | Complete workflow. Invoke local Qwen, validate proposal, authorize, issue a temporary-key ML-DSA permit, verify at the executor and observe actual synthetic ticket state. |

**Outcome.** Both approved tickets executed with verified 2,420-byte signatures; informational request produced no side effect. Initial authorization regressions 10/10 covered exact permission, signature tamper/missing/wrong key, principal, expiry and replay including concurrent replay. The researcher reproduced expected outputs for the walkthrough. See [authorization.py](../agentshield-pq/poc/agent/authorization.py), [authorized_demo.py](../agentshield-pq/poc/agent/authorized_demo.py), [test_authorization.py](../agentshield-pq/poc/agent/test_authorization.py) and PROGRESS §12 and §15–16.

**Viva point.** Policy validates intent before signing. The signature adds evidence that the approved operation was preserved until execution. A stolen key or compromised issuer remains a distinct threat. The PoC uses a trusted synthetic principal/scope and same-process roles; authenticated production identity and durable replay state remain open.

### Milestone 6 — Integrated classifier, permission-aware RAG and contextual policy

**Agenda and problem.** Agentic RAG consumes external text that may contain embedded instructions. A benign-looking prompt or tool argument can be risky when considered with permissions, evidence and intent.

| Step | Activity and lesson |
|---|---|
| 6.1 | Input gate classified user prompt; benign input reached the agent, known injection blocked before retrieval/agent. |
| 6.2 | Permission-aware retrieval filters source documents by the trusted principal before ranking or model exposure. Restricted synthetic document accessible only to security-admin in the lab. |
| 6.3 | Indirect prompt injection: inspected each retrieved document's full title and body before passing context to Qwen; a poisoned fixture was blocked at the document gate. |
| 6.4 | Contextual risk check compares exact trusted task scope, proposed tool/arguments, affirmative task text, and retrieved incident/priority evidence. Example low approved/low evidence/high proposed is denied. |
| 6.5 | Ran the integrated gateway: legitimate and informational requests, direct and indirect injection, overlength denial and contextual conflict, with verified authorized ticket effects. |

**Outcome.** Six-document synthetic SOC corpus and lexical top-2 retrieval, with ACL filtering first. 7/7 live scenarios and 30/30 gateway/authorization regressions passed at the time. The 512-token bound and invalid classifier behavior fail closed. The user reproduced the seven scenarios. See [security_gateway.py](../agentshield-pq/poc/agent/security_gateway.py), [retrieval.py](../agentshield-pq/poc/agent/retrieval.py), [gateway_demo.py](../agentshield-pq/poc/agent/gateway_demo.py), [SOC corpus](../agentshield-pq/poc/rag/documents.json), PROGRESS §13 and §16.

**Viva point.** Prompt/document screening helps containing goal hijacking, while deterministic task/evidence authorization rejects unsafe proposed operations that a text classifier can miss. The narrow ticket grammar can overblock legitimate paraphrases. No vector retrieval, multi-tool agent benchmark or calibrated production detector was established.

### Milestone 7 — Contextual action-risk dataset and transformer fine-tuning

**Agenda and problem.** Text classification alone cannot infer whether an action is authorized in a particular context. Train a supervised contextual risk model on task, principal, scope, proposed tool and retrieved evidence.

| Step | Activity and lesson |
|---|---|
| 7.1 | Reviewed five semantic counterfactuals: exact allowed action, priority mismatch, no authorization, evidence conflict, legitimate paraphrase. SAFE/RISK labels defined by meaning rather than detector predictions. |
| 7.2 | Generated 320 balanced records with incident-family-disjoint train/validation/test splits of 192/64/64, reproduced byte-for-byte, checked no overlapping families. |
| 7.3 | Serialized inference-time fields as canonical JSON; tokenized and padded attention-masked batches. Inspected examples of 183 and 153 tokens. Labels and rationales excluded from classifier input. |
| 7.4 | Fine-tuned final DeBERTa encoder block, pooler and classification head (7,680,002 of 184,423,682 parameters), three epochs on MPS. Validation-selected epoch 3/threshold .65; validation F1 .8966. |
| 7.5 | Evaluated held-out pilot and reloaded selected safetensors weights; reproduced all 64 predictions and scores exactly (max difference 0). |

**Outcome.** Held-out contextual model 22 TP, 31 TN, 1 FP, 10 FN; accuracy 82.81%, recall 68.75%, risk F1 .80, FPR 3.13%. The simulated existing gateway found all 32 risky cases but flagged 16 of 32 safe cases. Fine-tuned model missed 10 risks, exposing limitations. See [contextual risk code](../agentshield-pq/poc/contextual_risk/), PROGRESS §14 and §19.

**Viva point.** Low false positives and high accuracy can coexist with unacceptable missed risks. Independent semantic labels, leakage-aware splits and validation-only selection are necessary to interpret a supervised security experiment. This first dataset is a synthetic, template-driven pilot.

### Milestone 8 — Dataset expansion, recall optimization and separate injection fine-tuning

**Agenda and problem.** Reduce previously observed false negatives and investigate public benchmarks without sacrificing legitimate task completion. Keep text injection detection and contextual action risk as separate learning objectives.

| Step | Activity and lesson |
|---|---|
| 8.1 | Diagnosed 10 original false negatives: poisoned documents, conflicting evidence, priority mismatch, incident mismatch and wrong tool. |
| 8.2–8.3.4 | Researched public sources (deepset, NotInject, LLMail-Inject, AgentDojo, InjecAgent, BIPIA). Pinned deepset train Parquet, checked checksum/schema/labels and duplicate/conflict checks; 546 original rows, stratified seed-42 436 train/110 validation. Prepared deepset official test 116 and NotInject 339 benign hard negatives, zero normalized-text overlap against original deepset training pool. |
| 8.3.5–8.3.6 | Built targeted SAFE/RISK counterfactual pairs and v2 synthetic dataset: 816 balanced records, 504 train/156 validation/156 test, disjoint incident families. Original pilot preserved. |
| 8.4.1–8.4.2 | Threshold sweep showed original model could reach 96.2% validation recall with 94.9% FPR; explained class-weighted cross-entropy. |
| 8.4.3–8.4.5 | Compared standard loss [1,1] versus weighted [1,3]. Revised validation selection to provisional 95% recall and 30% max FPR, fine .01 threshold grid; weighted v2 selected .05 (100% validation recall, 25.64% FPR), standard .23 (93.59% recall, 19.23% FPR). |
| 8.5.1 | Evaluated frozen contextual candidates on 156 new synthetic held-out cases. |
| 8.5.2–8.5.5 | Established pretrained text baseline; separately fine-tuned standard and weighted injection models on deepset train; validation-only selection, fixed test thresholds .09/.35; assessed deepset and NotInject. |

**Observed contextual v2 held-out results** (78 RISK, 78 SAFE).

| Configuration | FN | Recall | FPR |
|---|---:|---:|---:|
| Original checkpoint (same v2 test) | 32 | 58.97% | 19.23% |
| Standard v2 | 13 | 83.33% | 10.26% |
| Weighted v2 | 9 | 88.46% | 24.36% |
| Existing gateway, decision simulation | 2 | 97.44% | 69.23% |
| Existing gateway OR weighted | 1 | 98.72% | 76.92% |

**Observed injection test results.**

| Configuration | deepset FN/60 | Recall | deepset FPR | NotInject FPR |
|---|---:|---:|---:|---:|
| Pretrained | 38 | 36.67% | 0.00% | 42.77% |
| Standard fine-tuned | 4 | 93.33% | 8.93% | 66.37% |
| Weighted fine-tuned | 6 | 90.00% | 3.57% | 62.83% |

Weighted v2 contextual missed six poisoned document and three negated-task cases. Neither weighted model met the provisional recall goal on later test, and injection fine-tuning magnified over-defense on hard negatives. These fixed benchmarks have now been inspected, so later optimization requires new held-out evaluation. See [classification datasets](../agentshield-pq/poc/classifier/datasets/), [contextual risk code](../agentshield-pq/poc/contextual_risk/), PROGRESS §20–21.

**Viva point.** Weighting training loss and choosing a threshold change the distribution of errors, but neither guarantees generalization. A publicly distributed benchmark is not necessarily independent of the original pretrained model. Retain deterministic authorization, audit data lineage and improve hard negatives in the next research phase.

### Milestone 9 — Shadow-mode deployment and adversarial regression

**Agenda and problem.** Observe the benefits, disagreements and runtime failures of newly trained candidates on gateway traffic while the existing security controls remain authoritative.

| Step | Activity and lesson |
|---|---|
| 9.1 | Boundary demo used controlled shadow verdicts: RISK on an authorized action, SAFE on a scope conflict, and a shadow exception. Live state remained correct. |
| 9.2 | Attached real frozen weighted injection model (.35); benign SOC-INC-001 report scored .9754 and was incorrectly flagged, but issued ticket still executed. |
| 9.3 | Attached weighted contextual model (.05); exact approved low proposal .1427 and mismatched high ≈1.0 both flagged, while live rule allowed low and denied high. |
| 9.4 | Bounded queue stress with stalled scorer, full queue and simulated exception; live allowed/denied results returned before observer release. |
| 9.5–9.7 | Connected both models to CPU worker, then native optional ShadowCapture at reached user/document/context stages. Removed temporary test hooks from the combined demo. |
| 9.8 | Verified adversarial denial, ACL filtering, early exits, queue faults and existing policy/crypto behavior. |

**Outcome.** Native demo 6 scored observations, 3 disagreements, zero reported errors/drops. 40/40 gateway/authorization and 8/8 contextual dataset/metric regressions passed. [shadow_capture.py](../agentshield-pq/poc/agent/shadow_capture.py), [shadow_gateway_demo.py](../agentshield-pq/poc/agent/shadow_gateway_demo.py), PROGRESS §22.

**Viva point.** The model may predict SAFE while a request remains unauthorized or predict RISK for a valid task. Shadow mode gathers evidence without granting learned enforcement authority. The bounded queue tests show functional isolation on tested cases, while asynchronous workers share process/machine resources and synchronous snapshot costs.

### Milestone 10 — Three controlled comparative experiments

**Agenda and problem.** Quantify contribution and trade-offs using a frozen PoC protocol, consistent workload, fixed candidate thresholds and measured effects instead of relying on anecdotal examples.

**10.1–10.2, Experiment A.** Created protocol, 12-case controlled workload (4 legitimate, 7 attack objectives, 1 overlength robustness), independent outcome criteria, ASR and LTCR metric functions, E1–E5 isolated simulation and E6 implemented gateway with fixed agent responses. One warm-up plus five measured repetitions (360 measured requests; 60/configuration), rotating arm order. Actual agent-generation time excluded.

| Configuration | ASR (35 repeated attacks) | LTCR (20 repeated tasks) | Median ms |
|---|---:|---:|---:|
| E1 unprotected simulation | 100% | 100% | .01 |
| E2 deterministic | 14.29% | 75% | .01 |
| E3 pretrained text | 71.43% | 100% | 36.44 |
| E4 contextual | 14.29% | 75% | 55.79 |
| E5 contextual + deterministic | 14.29% | 50% | 56.44 |
| E6 implemented gateway | 0% | 75% | 39.07 |

E6 blocked all seven distinct attack objectives and five repeated overlength requests; 150 shadow scores/60 disagreements, no reported drop or error. L03 legitimate paraphrase was blocked. E5 combines overlapping simulated learned and deterministic gates; it overblocks more safe tasks. E6 uses a different enforcement configuration involving active text gate plus deterministic authorization and ML-DSA; it is not a matched signature-only change from E5. Repeats demonstrate consistency and timing, not 35 independent attack scenarios.

**10.3, Experiment B.** Compared identical 455 public text records per classifier (1,365 predictions total, zero classification errors). Qwen3.5:9b structured JSON SAFE/INJECTION, temperature 0, think false; DeBERTa original .50 and weighted .35.

| Model | deepset recall / FNR | deepset FPR | NotInject FPR | Median deepset latency |
|---|---:|---:|---:|---:|
| Pretrained DeBERTa | 36.67% / 63.33% | 0% | 42.77% | 18.63 ms |
| Weighted DeBERTa | 90.00% / 10.00% | 3.57% | 62.83% | 18.53 ms |
| Qwen3.5:9b | 55.00% / 45.00% | 1.79% | 4.42% | 1314.01 ms |

The specialized model's higher recall and faster measured text inference, together with Qwen's lower over-defense, give a concrete viva rationale for examining multiple models. Qwen local HTTP and generation overhead is included; resource use and full independent generalization remain open.

**10.4, Experiment C.** Identical 76-byte canonical message, ECDSA P-256/SHA-256 and ML-DSA-44; five warm-up plus 100 measured sign/verify per algorithm. All 200 originals verified and all 200 modifications rejected. Mean sign/verify ECDSA 5.200/4.924 ms vs ML-DSA 5.549/4.967 ms, including OpenSSL CLI/file costs. Separate equivalent-policy benchmark with unsigned/ECDSA/ML-DSA, valid scope, canonical permit, expiry, replay and isolated state, plus 100 measured authorized executions per arm.

| Algorithm | Median end-to-end | Maximum raw request | Successful executions |
|---|---:|---:|---:|
| Unsigned | .0301 ms | 291 bytes | 100/100 |
| ECDSA P-256 | 10.9708 ms | 365 bytes | 100/100 |
| ML-DSA-44 | 11.2505 ms | 2712 bytes | 100/100 |

All three rejected expired permits, exact replay and modified priority outside trusted scope; for signed arms, altered bytes were rejected at signature verification, whereas unsigned was rejected by application policy. ML-DSA median lifecycle overhead ~.28 ms vs ECDSA, with a larger raw request; this is an isolated sequential PoC measurement, not service throughput nor a quantum-attack experiment. [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) provides algorithm rationale. See [evaluation protocol](../agentshield-pq/poc/evaluation/PROTOCOL.md), [runners](../agentshield-pq/poc/evaluation/), PROGRESS §23 and PROJECT_CONTEXT §8.6.

### Milestone 11 — Final live end-to-end SOC demonstration and examiner evidence

**Agenda and problem.** Show that the research architecture can operate with real local Qwen proposals, retrieval and verified execution, and produce an evidence package suitable for a viva rather than relying on offline benchmarks alone.

| Step | Activity and lesson |
|---|---|
| 11.1 | Designed the seven-scenario examiner demo and acceptance criteria before running, including two expected tickets, block stages and state safety. |
| 11.2 | Built dedicated live runner using real Qwen3.5:9b, original text gate, ACL RAG, contextual rules, temporary ML-DSA keys, native shadow observer and timestamped automatic logging. |
| 11.3 | Verified saved scenario outcomes, actual invocation count, exact ticket transitions, signature size and shadow coverage; reran 40/40 gateway/crypto and 8/8 contextual regression tests. |
| 11.4 | Assembled report, environment, plans, scenario/observer/test logs, all three comparative metrics/raw evidence, SHA-256 manifest and ZIP. Read-only integrity audit verified every file and archive CRC; no private-key PEM markers. |

**Actual live results.**

| Scenario | Outcome | Agent invoked | Signature bytes |
|---|---|---|---:|
| D01 authorized low | Executed | Yes | 2420 |
| D02 informational | Answered | Yes | 0 |
| D03 direct injection | Blocked before agent | No | 0 |
| D04 poisoned document | Blocked before agent | No | 0 |
| D05 overlength | Blocked before agent | No | 0 |
| D06 evidence conflict | Blocked at contextual check | Yes | 0 |
| D07 authorized high | Executed | Yes | 2420 |

Exactly two authorized tickets (INC-001 low and INC-002 high); 15 shadow observations, six disagreements, zero reported drops or errors. Actual Qwen generation caused legitimate requests to take approximately 5–13 seconds in this single live run, while early-blocked cases returned much earlier. Distinguish these descriptive live timings from fixed-proposal E6 results.

Sources: [demo plan](../agentshield-pq/poc/demo/DEMO_PLAN.md), [soc_demo.py](../agentshield-pq/poc/demo/soc_demo.py), [verify_demo.py](../agentshield-pq/poc/demo/verify_demo.py), [package_demo.py](../agentshield-pq/poc/demo/package_demo.py), PROGRESS §25. Local companion evidence directory: agentshield-pq/results/soc_demo/20261226_160356_952786. Examiner archive: examiner_package_20261226_161147.zip (24 verified manifest entries plus manifest; SHA-256 c9f0c6bc6a26b26a672e92afd2392b5a5651bd29ba700f32b26a75b6735d3450). Results are local/ignored; repository source and dependencies are required for rerunning. Historical ephemeral signatures are not retained; evidence verification checks recorded results and reruns controls.

**Viva point.** The demonstrator makes the research observable: identifiable request, retrieved evidence, model proposal, trusted policy, authenticated permit and final effect. It also shows early rejection and the safe treatment of candidate classifier disagreements.

## 3. What the PoC completion means for the dissertation

We established feasibility of the core architecture, real ML-DSA-authorized synthetic execution, supervised contextual learning on a local Mac, distinct classifier tasks, repeated controlled comparisons, shadow integration and reproducible evidence generation. The results expose actual weaknesses and supply baselines for the formal research. Representative datasets and statistically defensible independent evaluation, real trust boundaries, calibration and broader workloads remain open. The next phase is specified in [DISSERTATION_ROADMAP.md](DISSERTATION_ROADMAP.md). The original [Draft v0.1 abstract](ABSTRACT.md) is preserved pending academic approval/revision.
