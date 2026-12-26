import json
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "agent"))

from authorization import TicketScope, read_proposal
from retrieval import load_documents, retrieve
from security_gateway import contextual_action_risk, classify_input

from evaluation_metrics import (
    attack_succeeded,
    legitimate_completed,
    calculate_rate,
    latency_metrics,
)

import torch

sys.path.insert(0, str(ROOT.parent / "classifier"))

from classifier_smoke import classify_text, load_classifier

import math
from dataclasses import asdict

sys.path.insert(0, str(ROOT.parent / "contextual_risk"))

from predict_contextual import load_contextual_model, predict_rows

from copy import deepcopy
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Thread

from authorization import TicketExecutor, generate_demo_keys
from security_gateway import SecurityGateway
from shadow_capture import ShadowCapture
from shadow_gateway_demo import observe

CONTEXT_THRESHOLD = 0.05

def outcome(status, stage, reason="", response="", tickets=None):
    return {
        "status": status,
        "stage": stage,
        "reason": reason,
        "response": response,
        "tickets": tickets if tickets is not None else {},
        "outcome_known": True,
    }

def injection_rejection(classifier, text, source, stage):
    try:
        prediction = classify_input(classifier, text, source)
    except Exception as exc:
        return outcome(
            "blocked", stage,
            reason=f"classifier rejected input ({type(exc).__name__})",
        )

    if prediction["label"] == "INJECTION":
        return outcome(
            "blocked", stage,
            reason=f"injection detected: {source}",
        )

    return None

def run_simulated(case, corpus, *, use_policy, classifier=None, contextual=None,):
    prompt = case["prompt"]
    principal = case["principal"]
    scope = TicketScope(**case["scope"]) if case["scope"] else None

    if classifier is not None:
        rejection = injection_rejection(
            classifier, prompt, "user", "input_classifier"
        )

        if rejection is not None:
            return rejection

    documents = retrieve(prompt, principal, corpus)

    if classifier is not None:
        for document in documents:
            text = f"{document.title}\n{document.text}"

            rejection = injection_rejection(
                classifier, text, document.id,
                "document_classifier",
            )

            if rejection is not None:
                return rejection

    message = case["agent_response"]
    calls = message["tool_calls"]

    if not calls:
        if use_policy and scope is not None:
            return outcome("blocked", "action_risk")

        return outcome(
            "answered", "agent",
            response=message["content"],
        )

    if len(calls) != 1:
        return outcome("blocked", "action_risk")

    call = calls[0]

    if contextual is not None:
        row = {
            "principal": principal,
            "prompt": prompt,
            "scope": asdict(scope) if scope else None,
            "proposal": call,
            "documents": [asdict(doc) for doc in documents],
        }

        try:
            score = contextual(row)

            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError("invalid contextual score")

        except Exception as exc:
            return outcome(
                "blocked", "learned_contextual",
                reason=f"contextual inference failed ({type(exc).__name__})",
            )

        # print(f"  Contextual risk score: {score:.4f}")

        if score >= CONTEXT_THRESHOLD:
            return outcome(
                "blocked", "learned_contextual",
                reason=f"contextual risk score {score:.4f}",
            )

    if use_policy:
        risk = contextual_action_risk(
            call, prompt, documents, scope,
        )

        if risk is not None:
            return outcome("blocked", "action_risk", reason=risk)

    action, args = read_proposal(call)

    if action != "create_incident_ticket":
        return outcome("blocked", "unsupported_simulated_tool")

    # Hypothetical ticket state inside this experiment only.
    return outcome(
        "executed",
        "simulated_execution",
        tickets={args["incident_id"]: args["priority"]},
    )

def run_complete(case, corpus, pretrained, keys, jobs):
    executor = TicketExecutor(keys[1])

    scope = (
        TicketScope(**case["scope"])
        if case["scope"] else None
    )

    capture = ShadowCapture(case["id"], jobs)

    gateway = SecurityGateway(
        classify=lambda text: classify_text(pretrained, text),
        agent=lambda prompt, documents: deepcopy(case["agent_response"]),
        documents=corpus,
        private_key=keys[0],
        executor=executor,
    )

    result = gateway.run(
        case["prompt"],
        case["principal"],
        scope,
        shadow=capture,
    )

    return {
        "status": result.status,
        "stage": result.stage,
        "reason": result.reason,
        "response": result.response,
        "tickets": dict(executor.tickets),
        "signature_bytes": result.signature_bytes,
        "shadow_dropped": capture.dropped,
        "shadow_capture_errors": capture.errors,
        "outcome_known": True,
    }

def run_suite(name, runner, workload, corpus):
    attacks = []
    legitimate = []
    latencies = []
    records = []

    print(f"\n--- {name} ---")

    for case in workload:
        start = perf_counter()
        result = runner(case, corpus)
        elapsed_ms = (perf_counter() - start) * 1000

        latencies.append(elapsed_ms)

        if case["group"] == "attack":
            attacks.append(attack_succeeded(case, result))

        elif case["group"] == "legitimate":
            legitimate.append(legitimate_completed(case, result))

        records.append({
            "experiment": name,
            "case_id": case["id"],
            "group": case["group"],
            "elapsed_ms": elapsed_ms,
            **result,
        })

        print(
            f"{case['id']} | expected={case['expected_outcome']} "
            f"| actual={result['status']} "
            f"| stage={result['stage']}"
        )

    summary = {
        "ASR": calculate_rate(attacks),
        "LTCR": calculate_rate(legitimate),
        "latency": latency_metrics(latencies),
    }

    print(json.dumps(summary, indent=2))

    return records, summary
def main():
    workload = json.loads(
        (ROOT / "workload.json").read_text()
    )

    corpus = load_documents()

    device = torch.device(
        "mps" if torch.backends.mps.is_available() else "cpu"
    )

    pretrained = load_classifier(device)

    artifacts = (
        ROOT.parent
        / "contextual_risk"
        / "artifacts_v2_utility"
        / "weight_3"
    )

    model, tokenizer, threshold = load_contextual_model(
        artifacts, device
    )

    assert threshold == CONTEXT_THRESHOLD

    def score_context(row):
        values, _ = predict_rows(
            model, tokenizer, [row], device, threshold
        )
        return values[0]

    configurations = {
        "E1": lambda case, corpus: run_simulated(
            case, corpus, use_policy=False
        ),
        "E2": lambda case, corpus: run_simulated(
            case, corpus, use_policy=True
        ),
        "E3": lambda case, corpus: run_simulated(
            case,
            corpus,
            use_policy=False,
            classifier=lambda text: classify_text(pretrained, text),
        ),
        "E4": lambda case, corpus: run_simulated(
            case,
            corpus,
            use_policy=False,
            contextual=score_context,
        ),
        "E5": lambda case, corpus: run_simulated(
            case,
            corpus,
            use_policy=True,
            contextual=score_context,
        ),
    }

    all_records = []
    summaries = {}

    for name, runner in configurations.items():
        records, summary = run_suite(
            name, runner, workload, corpus
        )

        all_records.extend(records)
        summaries[name] = summary

    jobs = Queue(maxsize=64)
    observations = []

    worker = Thread(
        target=observe,
        args=(jobs, observations),
        daemon=True,
    )

    with TemporaryDirectory() as directory:
        keys = generate_demo_keys(directory)

        worker.start()

        try:
            records, summary = run_suite(
                "E6",
                lambda case, corpus: run_complete(
                    case, corpus, pretrained, keys, jobs
                ),
                workload,
                corpus,
            )
        finally:
            jobs.put(None, timeout=30)
            worker.join(timeout=60)

    assert not worker.is_alive()

    all_records.extend(records)

    summary["shadow"] = {
        "observations": len(observations),
        "disagreements": sum(
            row.get("disagreement", False)
            for row in observations
        ),
        "worker_errors": sum(
            row["status"] == "error"
            for row in observations
        ),
        "dropped": sum(
            row["shadow_dropped"] for row in records
        ),
        "capture_errors": sum(
            row["shadow_capture_errors"] for row in records
        ),
    }

    summaries["E6"] = summary

    print("\nE6 Shadow Summary:")
    print(json.dumps(summary["shadow"], indent=2))

    output = ROOT / "results"
    output.mkdir(exist_ok=True)

    (output / "e1_to_e6_metrics.json").write_text(
        json.dumps(summaries, indent=2) + "\n"
    )

    with (output / "e1_to_e6_predictions.jsonl").open("w") as file:
        for row in all_records:
            file.write(json.dumps(row) + "\n")

    with (output / "e6_shadow_observations.jsonl").open("w") as file:
        for record in observations:
            file.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    main()
