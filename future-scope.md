- **AgentShield-PQ — Architecture discussion, decisions and future scope**
  - Purpose: document the architecture discussion and the proposed extensions to the M.Tech dissertation.
  - The project investigates a context-aware security gateway for agentic RAG applications, using a simulated Security Operations Centre (SOC) assistant.
  - Core research areas are prompt injection detection, permission-aware retrieval, contextual action-risk detection, independent authorization and post-quantum cryptographic protection of approved actions.
  - The ideas below include existing architectural choices, agreed additions and proposed future extensions. Implementation and evaluation status should be tracked separately in `PROGRESS.md`.

- **1. Prompt injection detection**
  - Use the pretrained Protect AI DeBERTa-v3 prompt injection model to classify user prompts as `SAFE` or `INJECTION` before the LLM receives them.
  - Apply the same text classifier to potentially malicious instructions in retrieved documents and uploaded files.
  - Fine-tune the pretrained model for enterprise and cybersecurity-specific language, indirect injections, obfuscated attacks and legitimate security-related text that resembles an attack.
  - Further fine-tuning requires labeled examples and separate training, validation and held-out test datasets.
  - Evaluate generalization on unseen attacks, false negatives, false positives and benign hard negatives. Neither pretraining nor fine-tuning guarantees detection of every attack.
  - Future extension: support long documents through chunk-level inspection, with additional checks for instructions spanning multiple chunks.

- **2. User-uploaded files and document ingestion**
  - Introduce file uploads as an additional source of information for the SOC agent, alongside the existing knowledge base.
  - Validate supported file formats, extract text and reject empty or invalid content.
  - Calculate content hashes to identify exact duplicates and preserve document versions. Deduplication must respect permissions and document provenance.
  - Inspect extracted text for prompt injections before admitting approved documents or chunks to the knowledge base.
  - Attach document identifiers, source, version, tenant or ownership information, access-control metadata and incident metadata as appropriate.
  - Generate and store embeddings during ingestion if semantic retrieval is introduced.
  - For a user uploading an incident report and requesting ticket creation, inspect the uploaded information, extract relevant evidence, assess the incident, and apply the same action-risk and authorization controls as a regular RAG request.
  - Uploaded content is untrusted evidence. An upload alone does not establish the truth of the contents or grant the user additional permissions.
  - Future extension: support PDF, text, office documents and other formats, subject to file validation and secure parsing.

- **3. Secure RAG retrieval**
  - The purpose of secure retrieval is to give the LLM relevant evidence that the authenticated user is authorized to access.
  - Establish user identity through a trusted authentication mechanism.
  - Apply role-based access control (RBAC) and document access-control lists (ACLs), including tenant isolation where applicable.
  - Filter by incident identifiers or other trusted metadata when relevant to the request.
  - Rank the authorized candidate documents and select the most relevant subset.
  - Validate document integrity and inspect retrieved content before it reaches the LLM.
  - The current retrieval design uses lexical keyword overlap with greater weighting for title matches and selects the top relevant authorized documents. The LLM receives already-ranked documents.
  - Future extension: introduce semantic embeddings, vector search, hybrid retrieval and optional reranking for better relevance. Apply authorization within retrieval and verify it before returning results.
  - Embeddings can be generated during ingestion, independently of user queries. Query-time retrieval uses the authenticated user's permissions and the stored document metadata.
  - These retrieval techniques are established practices in enterprise RAG. The research contribution should be evaluated through the integrated AI and cryptographic security controls and comparative experiments.

- **4. Document inspection**
  - Access control determines whether a user may retrieve a document. Content inspection detects potentially malicious instructions within an accessible document.
  - Inspect document titles and content using the prompt injection classifier before submitting retrieved evidence to the LLM.
  - An authorized incident report may still contain instructions intended to redirect the LLM, disclose sensitive information or create an unauthorized ticket.
  - Perform inspection at ingestion for eligible documents and again at query time for selected documents or chunks. This keeps runtime inspection focused on content that can influence the agent.
  - Future extensions include chunk-level inspection, inspection of combinations of retrieved chunks, document provenance verification and evidence-conflict detection.

- **5. LLM agent and tool selection**
  - Qwen is the proposed SOC assistant that interprets the user's request, synthesizes responses from retrieved evidence and proposes structured tool calls when an action is needed.
  - Document relevance ranking takes place in the retrieval subsystem before LLM inference.
  - Define tool names, descriptions, required parameters and allowed values through developer-controlled tool schemas.
  - The initial tool is `create_incident_ticket`, with arguments including `incident_id` and `priority` (`low`, `medium` or `high`).
  - Additional candidate tools include incident lookup, ticket updates and escalation. Each additional tool requires its own permission and argument-validation policies.
  - Tool selection is influenced by user intent, retrieved evidence and tool descriptions. Incident severity and priority can inform selection when escalation rules are introduced.
  - The LLM proposes actions. The independent gateway validates and authorizes them before execution.
  - The LLM can generate informational responses grounded in retrieved records, including document identifiers for traceability.

- **6. Contextual action-risk detection**
  - A contextual action is a tool operation proposed by the agent whose suitability must be evaluated against the user request, available evidence and the permitted task.
  - Compare the proposed tool and arguments with user intent, trusted identity and scope, retrieved incident evidence and applicable policies.
  - Examples of unsafe actions include the wrong tool, mismatched incident ID, inconsistent priority, conflicting evidence and actions the user did not request.
  - Use deterministic validation for explicit security rules and task-specific AI classification to investigate risks that may be harder to express through rules alone.
  - Train a separate DeBERTa-based contextual risk classifier on labeled full-context examples with `SAFE` and `RISK` labels. It can reuse the pretrained transformer initialization but needs task-specific training and evaluation.
  - Maintain independent authorization regardless of contextual classifier confidence.
  - Future extension: expand the contextual classifier inputs to include incident assessment results, document provenance, organizational policy and relevant human approvals.
  - Distinguish incident severity (potential impact), ticket priority (response urgency) and action risk (whether the proposed operation is unsafe or inappropriate).

- **7. Incident severity and ticket priority assessment**
  - The existing architectural design checks the consistency of the requested, proposed and documented incident priority.
  - Future extension: introduce a dedicated incident assessment stage that establishes severity and recommends ticket priority using validated evidence.
  - Potential assessment factors include affected assets, asset criticality, business impact, evidence of compromise, data exposure, attack scope and response urgency.
  - Start with an explainable rule-based severity assessment based on SOC policies. Compare a supervised incident classification model or LLM-assisted evidence extraction later if suitable labeled data is available.
  - Severity and recommended priority may differ based on organizational response policies.
  - Include the assessment output in contextual risk detection along with user intent, retrieved evidence, LLM-proposed action and trusted policy.
  - The exact ticket priority should be determined through the approved scope and independently checked before execution. Handle inconsistent or insufficient evidence through clarification, review or denial.

- **8. Dynamic trusted scope and authorization**
  - Trusted authorization should be determined independently of the LLM using authenticated identity, RBAC, user intent, validated evidence, organizational policy and any required human approval.
  - Allow the LLM to help interpret the user's request, while the trusted authorization service derives and validates the exact permitted action scope.
  - Check the requested tool, incident ID, priority, allowed argument fields and any additional permissions or operational constraints.
  - Keep document-level access authorization and tool/action authorization as distinct checkpoints.
  - For high-risk or ambiguous operations, consider explicit user confirmation or human approval according to policy.
  - **Agreed decision — explain authorization denials and suggest next steps.**
    - The authorization service should return a structured reason for denial, such as insufficient role permissions or an action outside the approved scope.
    - The LLM or UI should clearly explain that reason and recommend the applicable access request, administrator approval or authorized alternative.
    - Only disclose access guidance appropriate for the authenticated user's permissions. Avoid revealing restricted document content or sensitive policy details.
    - Record the authorization decision and correlation identifier in the audit trail.
    - Example: a Security Operator attempting high-priority ticket creation may be directed to the organization's escalation or access-request process if that action requires additional permissions.

- **9. Post-quantum action authorization and verification**
  - Use ML-DSA-44 to digitally sign an approved action permit and protect its authenticity and integrity between the trusted signer and executor.
  - Validate authorization before issuing the execution permit. The signature represents approval of the exact action that the executor may perform.
  - A permit should bind the user identity, action, arguments, unique request ID, intended executor, issuance time and expiry time.
  - The tool executor verifies the signature against the trusted public key, checks permit validity and scope, and prevents replay before performing the approved operation.
  - An attacker changing an approved ticket's incident ID or priority invalidates its signature.
  - Signing an incoming request may also authenticate its origin through an appropriate identity protocol. That would be a separate purpose from signing an approved execution permit.
  - Sign each execution permit with the private key and verify it with the public key. Verification is a separate operation from signing.
  - PQC digital signatures protect action authenticity and integrity. Prompt injection classifiers, access control and authorization address other parts of the threat model.

- **10. Earlier-stage cryptographic protection and document tampering**
  - **Agreed decision — plan cryptographic protection before the action authorization stage as well.**
    - Introduce PQC-backed document provenance and integrity verification for approved knowledge-base documents.
    - At ingestion, calculate the document fingerprint and digitally sign an approved provenance record binding the content hash, document ID, version, source and relevant metadata.
    - At storage, protect the document, signature, provenance record and trusted public key against unauthorized modification or substitution.
    - At retrieval, recalculate the document hash and verify the signature and provenance before passing the content to the LLM. Verify derived chunks using authenticated chunk hashes or an equivalent authenticated manifest if chunking is introduced.
    - Reject or quarantine documents with failed integrity verification, and provide an appropriate explanation or audit event.
    - A valid document signature proves authenticity and integrity relative to a trusted signer. Document inspection is still required because malicious instructions can exist in content before signing.
    - Maintain provenance for user-uploaded files, distinguishing verified publisher signatures from signatures attesting to ingestion of unverified source material.
  - Future extensions include authenticated communication between gateway components, verified document versions and cryptographically verifiable audit records.
  - Apply the appropriate control at each trust boundary because manipulation can occur in user requests, stored documents, retrieval results, LLM proposals and action delivery.

- **11. Content hashing and choice of cryptographic algorithms**
  - **Agreed decision — introduce content hashing as part of the proposed architecture.**
    - Use SHA-256 as the initial content fingerprint for exact duplicate detection, document modification checks, version identification and audit references.
    - Calculate digests consistently over the defined document bytes. Record the hash algorithm and the representation being hashed.
    - Digitally sign the digest together with trusted provenance metadata using ML-DSA-44 and a well-defined encoding.
    - Recompute the digest and verify the signature before trusting the content and its associated signed metadata.
  - SHA-256 is an unkeyed, deterministic hash function that produces a fixed-size content fingerprint. ML-DSA is a keyed digital signature algorithm that authenticates the signer and protects the integrity of the signed message.
  - ML-DSA uses hash functions internally, but its signature output is unsuitable as a stable content fingerprint because signatures can differ for identical content and require signing keys.
  - An attacker can modify content and calculate a new SHA-256 hash. A trusted ML-DSA signature covering the original hash and metadata prevents the attacker from authenticating a replacement using the legitimate signing identity without access to its private key.
  - Evaluate hash and signature algorithm choices against the project's post-quantum security objectives and expected security strength. Keep the design open to compatible alternative hash algorithms if required by the final research criteria.

- **12. Cryptographic key management**
  - Keep signing private keys within a trusted signing component with independently enforced authorization.
  - The LLM should have no access to signing keys or unrestricted signing capabilities.
  - Use trusted public keys for verification and authenticate any public-key distribution or replacement.
  - Maintain separate signing authority or key roles for document provenance and action permits where applicable.
  - Future enterprise extensions include an isolated keystore, a compatible key management service (KMS) or hardware security module (HSM), access controls, key rotation, revocation and key-use auditing.
  - Define how compromised or revoked signing keys affect existing documents and permits, including appropriate verification and recovery procedures.

- **13. Centralized gateway and auditability**
  - The security gateway coordinates identity, input inspection, secure retrieval, document verification, LLM interaction, contextual risk checks, authorization and cryptographically verified execution.
  - Maintain security controls outside the LLM and route supported tool execution through the trusted enforcement path.
  - Return understandable outcomes for successful requests, denied permissions, unsafe proposals and invalid documents or permits.
  - Future extension: provide structured security audit logs containing request identifiers, document/version references, decisions, reason codes and relevant verification results while avoiding unnecessary sensitive content.
  - Introduce additional enterprise tools and LLMs through defined interfaces so the security gateway can be reused across agentic applications.

- **14. Proposed evaluation and research extensions**
  - Compare pretrained and fine-tuned injection classifiers, contextual classifiers and deterministic rules using independent held-out samples.
  - Include direct, indirect, obfuscated and unseen injection attacks, benign hard negatives, conflicting evidence, scope violations and incorrect action proposals.
  - Evaluate permission-aware retrieval and document provenance against unauthorized access, content tampering, metadata substitution and incorrect document versions.
  - Evaluate authorized, modified, forged, expired and replayed permits through the trusted executor.
  - Compare unsigned, classical-signature and ML-DSA-based execution scenarios under matched conditions.
  - Measure attack detection recall, false-positive rate, legitimate task completion, unauthorized action rate, retrieval quality, cryptographic overhead, action latency and signature sizes where applicable.
  - Distinguish established RAG capabilities from the evaluated contribution of the integrated AI, authorization and PQC controls. Establish research novelty through literature review and comparative evidence.
  - Prioritize the core gateway and controlled end-to-end evaluation. Treat richer file handling, semantic retrieval, severity assessment, document provenance and deployment-grade key management as proposed extensions, with document provenance and content hashing now explicitly agreed for planning.

- **Summary of newly agreed decisions**
  - Provide clear authorization denial reasons and actionable access guidance through the agent or UI, based on trusted authorization results.
  - Extend cryptographic protection to earlier stages, including document provenance and integrity verification during ingestion and retrieval.
  - Introduce SHA-256 content hashing for deduplication, integrity checks and document identification, combined with ML-DSA signatures where authenticity is required.
  - Preserve the distinction between content hashing and digital signing because they fulfill complementary security requirements.
