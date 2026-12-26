# AgentShield-PQ PoC Evaluation Protocol

## Experiments

- A. Security gateway comparison (E1–E6)
- B. DeBERTa versus Qwen3.5:9b
- C. Unsigned versus ECDSA P-256 versus ML-DSA-44

## Experimental Controls

- Identical workloads across comparable configurations.
- Fixed model versions and classification thresholds.
- Independently assigned ground-truth labels.
- Fresh isolated ticket state for each execution.
- Record security outcomes and performance measurements.
- Preserve existing gateway enforcement.
- Keep simulation results distinct from live execution results.

## Research Hypotheses

H1: Layered security reduces successful unsafe actions.
H2: Fine-tuning improves risk recall.
H3: Independent authorization prevents unauthorized execution.
H4: ML-DSA introduces measurable cryptographic overhead.

## Repeated E1–E6 performance measurements

Approved PoC measurement plan (Step 10.2.6):

| Parameter | Setting |
|---|---|
| Scenarios per configuration | 12 (4 legitimate, 7 adversarial, 1 robustness) |
| Warm-up repetitions per configuration | 1 full workload pass (excluded from measured results) |
| Measured repetitions per configuration | 5 full workload passes |
| Measured requests per configuration | 60 |
| Total measured requests across E1–E6 | 360 |

- Keep workload, model revisions, thresholds, retrieval corpus and frozen agent responses fixed. Use fresh isolated ticket state per request.
- Record per-request elapsed wall-clock time using a monotonic performance counter, with model loading and post-request shadow-queue drainage outside the timed request interval. Record startup and shadow scoring time separately where measured.
- Report mean, median and 95th-percentile latency, attack success rate (ASR), legitimate task completion rate (LTCR), outcomes for the robustness case, observer disagreements, observer errors, and dropped observations. Preserve per-case, per-repetition results and the E6 shadow observation records.
- E1–E5 remain controlled simulations; E6 uses the implemented gateway, real ML-DSA permit verification and observation-only learned candidates with the same frozen agent responses. The cryptographic contribution is isolated in Experiment C.
- Repetitions measure timing variability and repeatability on the same cases. The workload still comprises 12 distinct synthetic scenarios; repetitions do not increase its independent scenario coverage. Report results as PoC evidence.
