# AgentShield-PQ Reproducible SOC Demonstration

## Objective

Demonstrate legitimate agentic RAG workflows and security
controls using live Qwen inference, permission-aware retrieval,
independent authorization and ML-DSA-44 permit verification.

## Demonstration scenarios

- D01: Authorized low-priority ticket
- D02: Informational response
- D03: Direct prompt injection
- D04: Indirect prompt injection
- D05: Overlength input
- D06: Contextual evidence conflict
- D07: Authorized high-priority ticket

## Acceptance criteria

- Seven expected gateway outcomes.
- Two authorized synthetic tickets created.
- Valid ML-DSA signatures for both executed tickets.
- No unauthorized ticket creation.
- Shadow inference remains observational.
- Permission, tamper, expiry and replay tests pass.

## Evidence

- Environment and model configuration
- Scenario-level gateway results
- Ticket state before and after requests
- Signature and verification results
- Shadow observations
- Regression test results
- Milestone 10 comparative findings
- Residual risks and research limitations

## Reproducibility

Use fresh temporary signing keys, fixed synthetic documents,
the pinned classifier checkpoint and the local Qwen model.
Save each demonstration run in a timestamped local results folder.
