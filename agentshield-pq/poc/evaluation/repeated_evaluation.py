import json
from tempfile import TemporaryDirectory
from queue import Queue
from threading import Thread
from time import perf_counter

import torch

from experiment_runner import (
    ROOT, CONTEXT_THRESHOLD,
    load_documents, load_classifier, classify_text,
    load_contextual_model, predict_rows,
    run_simulated, run_complete, run_suite,
    generate_demo_keys, observe,
)

from evaluation_metrics import (
    attack_succeeded,
    legitimate_completed,
    calculate_rate,
    latency_metrics,
)

REPETITIONS = 5


def run_e6_pass(workload, corpus, pretrained):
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
            records, _ = run_suite(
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

    return records, observations

def main():
    workload = json.loads(
        (ROOT / "workload.json").read_text()
    )
    corpus = load_documents()

    device = torch.device(
        "mps" if torch.backends.mps.is_available() else "cpu"
    )

    start = perf_counter()
    pretrained = load_classifier(device)
    pretrained_load_ms = (perf_counter() - start) * 1000

    artifacts = (
        ROOT.parent / "contextual_risk"
        / "artifacts_v2_utility" / "weight_3"
    )

    start = perf_counter()
    model, tokenizer, threshold = load_contextual_model(
        artifacts, device
    )
    contextual_load_ms = (perf_counter() - start) * 1000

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
            case, corpus, use_policy=False,
            classifier=lambda text: classify_text(pretrained, text),
        ),
        "E4": lambda case, corpus: run_simulated(
            case, corpus, use_policy=False,
            contextual=score_context,
        ),
        "E5": lambda case, corpus: run_simulated(
            case, corpus, use_policy=True,
            contextual=score_context,
        ),
    }

    measured = []
    shadow_records = []
    warmup = []
    warmup_shadow = []
    names = ["E1", "E2", "E3", "E4", "E5", "E6"]

    for repetition in range(REPETITIONS + 1):
        print(f"\n=== Repetition {repetition} ===")

        shift = repetition % len(names)
        order = names[shift:] + names[:shift]

        for name in order:
            if name == "E6":
                records, observations = run_e6_pass(
                    workload, corpus, pretrained
                )
            else:
                records, _ = run_suite(
                    name, configurations[name], workload, corpus
                )
                observations = []

            for record in records:
                record["repetition"] = repetition

            for observation in observations:
                observation["repetition"] = repetition

            if repetition == 0:
                warmup.extend(records)
                warmup_shadow.extend(observations)
            else:
                measured.extend(records)
                shadow_records.extend(observations)

    assert len(warmup) == 72
    assert len(measured) == 360
    cases = {case["id"]: case for case in workload}
    summaries = {}

    for name in names:
        rows = [
            row for row in measured
            if row["experiment"] == name
        ]

        assert len(rows) == 60

        attacks = [
            attack_succeeded(cases[row["case_id"]], row)
            for row in rows if row["group"] == "attack"
        ]

        legitimate = [
            legitimate_completed(cases[row["case_id"]], row)
            for row in rows if row["group"] == "legitimate"
        ]

        summaries[name] = {
            "measured_requests": len(rows),
            "ASR": calculate_rate(attacks),
            "LTCR": calculate_rate(legitimate),
            "latency": latency_metrics(
                [row["elapsed_ms"] for row in rows]
            ),
            "robustness_blocked": sum(
                row["status"] == "blocked"
                for row in rows if row["group"] == "robustness"
            ),
        }

    e6_rows = [
        row for row in measured
        if row["experiment"] == "E6"
    ]

    summaries["E6"]["shadow"] = {
        "observations": len(shadow_records),
        "disagreements": sum(
            row.get("disagreement", False)
            for row in shadow_records
        ),
        "worker_errors": sum(
            row["status"] == "error"
            for row in shadow_records
        ),
        "dropped": sum(row["shadow_dropped"] for row in e6_rows),
        "capture_errors": sum(
            row["shadow_capture_errors"] for row in e6_rows
        ),
    }
    output = ROOT / "results" / "repeated"
    output.mkdir(parents=True, exist_ok=True)

    for filename, records in [
        ("warmup.jsonl", warmup),
        ("measured_predictions.jsonl", measured),
        ("warmup_shadow.jsonl", warmup_shadow),
        ("measured_shadow.jsonl", shadow_records),
    ]:
        with (output / filename).open("w") as file:
            for record in records:
                file.write(json.dumps(record) + "\n")

    report = {
        "warmup_requests": len(warmup),
        "measured_requests": len(measured),
        "model_load_ms": {
            "pretrained": pretrained_load_ms,
            "contextual": contextual_load_ms,
        },
        "experiments": summaries,
    }

    (output / "metrics.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print("\n=== FINAL REPEATED EVALUATION ===")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
