import json
from functools import cache
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter

import torch

import security_gateway
from authorization import TicketExecutor, generate_demo_keys
from retrieval import load_documents
from shadow_injection_demo import (
    PRINCIPAL, PROMPT, SCOPE, THRESHOLD as INJECTION_THRESHOLD,
    classify_text, load_candidate, load_classifier,
)
from shadow_contextual_demo import ARTIFACTS
from predict_contextual import load_contextual_model, predict_rows
from test_authorization import proposal
from train_evaluate import scores, tokenize_texts
from shadow_capture import ShadowCapture

SHADOW_DEVICE = torch.device("cpu")
THRESHOLDS = {"injection": INJECTION_THRESHOLD, "contextual": 0.05}


@cache
def candidate(kind):
    if kind == "injection":
        return load_candidate(SHADOW_DEVICE)

    model, tokenizer, threshold = load_contextual_model(ARTIFACTS, SHADOW_DEVICE)
    if threshold != THRESHOLDS[kind]:
        raise ValueError("unexpected contextual threshold")
    return model, tokenizer


def observe(jobs, observations):
    while True:
        job = jobs.get()
        if job is None:
            return

        metadata, payload = job
        kind = metadata["model"]
        threshold = THRESHOLDS[kind]
        start = perf_counter()

        try:
            model, tokenizer = candidate(kind)
            loaded = perf_counter()
            if kind == "injection":
                examples = tokenize_texts(tokenizer, [payload])
                score = scores(model, tokenizer, examples, SHADOW_DEVICE, 1)[0]
            else:
                values, _ = predict_rows(
                    model, tokenizer, [payload], SHADOW_DEVICE, threshold,
                )
                score = values[0]

            flagged = score >= threshold
            observations.append({
                **metadata,
                "status": "scored",
                "threshold": threshold,
                "score": score,
                "shadow_flagged": flagged,
                "disagreement": flagged != metadata["live_flagged"],
                "model_lookup_ms": round((loaded - start) * 1000, 2),
                "scoring_ms": round((perf_counter() - loaded) * 1000, 2),
            })
        except Exception as exc:
            observations.append({
                **metadata, "status": "error", "error": type(exc).__name__,
            })

def run_live_case(priority, keys, documents, live_classifier, jobs):
    executor = TicketExecutor(keys[1])
    capture = ShadowCapture(f"proposed_{priority}", jobs)

    gateway = security_gateway.SecurityGateway(
        classify=lambda text: classify_text(live_classifier, text),
        agent=lambda prompt, docs: {
            "tool_calls": [proposal(priority=priority)]
        },
        documents=documents,
        private_key=keys[0],
        executor=executor,
    )

    start = perf_counter()

    result = gateway.run(
        PROMPT, PRINCIPAL, SCOPE, shadow=capture,
    )

    live_ms = round((perf_counter() - start) * 1000, 2)

    expected_outcome = (
        ("executed", "execution") if priority == "low"
        else ("blocked", "action_risk")
    )

    expected_tickets = {"INC-001": "low"} if priority == "low" else {}

    assert (result.status, result.stage) == expected_outcome
    assert executor.tickets == expected_tickets
    assert len(result.classifications) == 2

    print(
        f"{capture.case_id} | live={result.status} at {result.stage} "
        f"| tickets={executor.tickets} | live_ms={live_ms} "
        f"| dropped={capture.dropped} | errors={capture.errors}"
    )

    return capture, executor, expected_tickets

def main():
    live_device = torch.device(
        "mps" if torch.backends.mps.is_available() else "cpu"
    )

    live_classifier = load_classifier(live_device)
    documents = load_documents()

    jobs = Queue(maxsize=8)
    observations = []
    captures = []
    ticket_checks = []

    worker = Thread(
        target=observe,
        args=(jobs, observations),
        daemon=True,
    )
    worker.start()

    try:
        with TemporaryDirectory() as directory:
            keys = generate_demo_keys(directory)

            for priority in ("low", "high"):
                capture, executor, expected = run_live_case(
                    priority, keys, documents, live_classifier, jobs,
                )
                captures.append(capture)
                ticket_checks.append((executor, expected))
    finally:
        jobs.put(None, timeout=30)
        worker.join(timeout=60)

    assert not worker.is_alive()
    assert all(
        executor.tickets == expected
        for executor, expected in ticket_checks
    )

    dropped = sum(capture.dropped for capture in captures)
    errors = sum(capture.errors for capture in captures)

    output = Path("results") / "shadow_m9_native_observations.jsonl"
    output.parent.mkdir(exist_ok=True)

    with output.open("w", encoding="utf-8") as file:
        for record in observations:
            line = json.dumps(record)
            print(line)
            file.write(line + "\n")

    disagreements = sum(
        record.get("disagreement", False)
        for record in observations
    )

    print("\n--- Observation Summary ---")
    print("Observations:", len(observations))
    print("Disagreements:", disagreements)
    print("Dropped:", dropped)
    print("Capture errors:", errors)

    assert dropped == errors == 0
    assert len(observations) == 6
    assert all(row["status"] == "scored" for row in observations)

    print("PASS: native gateway shadow integration verified")


if __name__ == "__main__":
    main()
