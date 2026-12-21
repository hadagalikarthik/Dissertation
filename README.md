# Dissertation
## Dissertation abstract — Draft version 0.1

The following is our preliminary abstract. I have deliberately avoided claiming any performance improvements before we have experimental results.

## Design and Development of a Context-Aware AI Security Gateway for Agentic RAG Applications Using Post-Quantum Cryptographic Authorization

The increasing adoption of Large Language Models (LLMs) and agentic Retrieval-Augmented Generation (RAG) systems in enterprise environments has introduced new cybersecurity challenges, including indirect prompt injection, manipulation of agent behaviour, unauthorised tool execution and integrity violations. Conventional security mechanisms may be insufficient to address the contextual and semantic nature of these threats. Furthermore, advancements in quantum computing raise concerns regarding the long-term security of conventional public-key cryptographic mechanisms.

This research proposes the design and development of a context-aware AI security gateway that integrates machine learning-based threat detection, deterministic security policy enforcement and post-quantum cryptographic authorisation. The proposed framework will employ fine-tuned pretrained transformer models to detect malicious instructions and evaluate the contextual risk of AI agent actions. An independent authorisation mechanism will validate proposed operations against predefined security policies, while the Module-Lattice-Based Digital Signature Algorithm (ML-DSA), standardised under NIST FIPS 204, will be used to provide cryptographically verifiable action authorisation.

The framework will be implemented and evaluated using a cybersecurity operations AI assistant operating within a controlled enterprise simulation environment. Publicly available security benchmarks and independently generated test datasets will be utilised to conduct comparative experiments against rule-based, machine learning-based and classical cryptographic security mechanisms. Evaluation metrics will include classification accuracy, precision, recall, F1-score, attack success rate, legitimate task completion rate, cryptographic overhead and end-to-end processing latency.

The expected outcome is a functional real-time security gateway that demonstrates the feasibility, effectiveness and limitations of integrating AI-based threat detection with post-quantum cryptographic controls for securing agentic AI applications.

Keywords: Artificial Intelligence, Machine Learning, Agentic AI, Retrieval-Augmented Generation, Prompt Injection, Cybersecurity, Post-Quantum Cryptography, ML-DSA, Transformer Models, Runtime Security.

#### [PQC Articles and Advisories](./pqc-news-and-advisories.md)

### Architecture Diagram/Flow
![Architecture diagram](./images/Architecture.png)