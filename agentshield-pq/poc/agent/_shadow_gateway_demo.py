import json
from copy import deepcopy
from dataclasses import asdict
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
from shadow_queue_demo import try_enqueue
from predict_contextual import load_contextual_model, predict_rows
from test_authorization import proposal
from train_evaluate import scores, tokenize_texts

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

def run_live_case(priority, keys, documents, live_classifier):
    executor = TicketExecutor(keys[1])
    text_inputs = []
    action_inputs = []
    live_check = security_gateway.contextual_action_risk

    def classify_and_capture(text):
        verdict = classify_text(live_classifier, text)
        text_inputs.append(text)
        return verdict

    def check_and_capture(call, prompt, retrieved, scope):
        reason = live_check(call, prompt, retrieved, scope)
        action_inputs.append((call, prompt, retrieved, scope, reason))
        return reason

    gateway = security_gateway.SecurityGateway(
        classify=classify_and_capture,
        agent=lambda prompt, docs: {"tool_calls": [proposal(priority=priority)]},
        documents=documents,
        private_key=keys[0],
        executor=executor,
    )

    start = perf_counter()
    from unittest.mock import patch

    with patch.object(security_gateway, "contextual_action_risk", check_and_capture):
        result = gateway.run(PROMPT, PRINCIPAL, SCOPE)
    live_ms = round((perf_counter() - start) * 1000, 2)

    expected_outcome = (
        ("executed", "execution") if priority == "low"
        else ("blocked", "action_risk")
    )
    expected_tickets = {"INC-001": "low"} if priority == "low" else {}
    assert (result.status, result.stage) == expected_outcome
    assert executor.tickets == expected_tickets
    assert len(result.classifications) == len(text_inputs) == 2
    assert len(action_inputs) == 1

    case = f"proposed_{priority}"
    pending = [
        ({
            "case": case, "model": "injection", "source": verdict["source"],
            "live_flagged": verdict["label"] == "INJECTION",
        }, text)
        for verdict, text in zip(result.classifications, text_inputs)
    ]

    call, prompt, retrieved, scope, reason = action_inputs[0]
    pending.append((
        {
            "case": case, "model": "contextual", "source": "action_risk",
            "live_flagged": reason is not None,
        },
        {
            "principal": PRINCIPAL,
            "prompt": prompt,
            "scope": asdict(scope) if scope is not None else None,
            "proposal": deepcopy(call),
            "documents": [asdict(doc) for doc in retrieved],
        },
    ))

    print(
        f"{case} | live={result.status} at {result.stage} | "
        f"tickets={executor.tickets} | live_ms={live_ms}"
    )
    return pending, executor, expected_tickets

def main():
    live_device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    live_classifier = load_classifier(live_device)
    documents = load_documents()
    jobs = Queue(maxsize=8)
    observations = []
    dropped = []
    ticket_checks = []

    worker = Thread(target=observe, args=(jobs, observations), daemon=True)
    worker.start()

    try:
        with TemporaryDirectory() as directory:
            keys = generate_demo_keys(directory)
            for priority in ("low", "high"):
                pending, executor, expected = run_live_case(
                    priority, keys, documents, live_classifier,
                )
                ticket_checks.append((executor, expected))
                for job in pending:
                    status = try_enqueue(jobs, job)
                    if status != "queued":
                        dropped.append({**job[0], "status": status})
    finally:
        # Drain the queue after both live decisions have returned.
        jobs.put(None, timeout=30)
        worker.join(timeout=60)

    assert not worker.is_alive(), "shadow worker did not finish during teardown"
    assert all(executor.tickets == expected for executor, expected in ticket_checks)

    records = observations + dropped
    assert len(records) == 6, "expected one outcome per submitted observation"
    output = Path("results") / "shadow_m9_observations.jsonl"
    output.parent.mkdir(exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        for record in records:
            line = json.dumps(record)
            print(line)
            file.write(line + "\n")

    print(f"PASS: verified both live ticket states; saved {len(records)} observations")


if __name__ == "__main__":
    main()
