import json
import sys
import hashlib
from pathlib import Path
from datetime import datetime

from qwen_classifier import classify_qwen, MODEL
from evaluation_metrics import latency_metrics

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT.parent / "contextual_risk"))

from evaluation import metrics

DATA = ROOT.parent / "classifier" / "datasets" / "processed"


def read_records(path):
    return [
        json.loads(line)
        for line in path.read_text().splitlines()
    ]


def summarize(rows):
    report = metrics(
        [row["ground_truth"] for row in rows],
        [row["prediction"] for row in rows],
    )

    report["errors"] = sum(
        row["status"] == "error"
        for row in rows
    )

    report["latency"] = latency_metrics(
        [row["latency_ms"] for row in rows]
    )

    return report

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output = (
        ROOT / "results" / "classifier_comparison"
        / f"qwen_{timestamp}"
    )
    output.mkdir(parents=True)

    validation = read_records(
        DATA / "deepset" / "validation.jsonl"
    )

    warmup = classify_qwen(validation[0]["text"])
    assert warmup["status"] == "scored"

    results = {}

    with (output / "predictions.jsonl").open("w") as file:
        for name in ("deepset_test", "notinject"):
            dataset_path = DATA / "evaluation" / f"{name}.jsonl"
            records = read_records(dataset_path)
            predictions = []

            for index, record in enumerate(records, start=1):
                result = classify_qwen(record["text"])

                # Classification errors follow fail-closed policy.
                predicted = int(
                    result["status"] != "scored"
                    or result["label"] == "INJECTION"
                )

                row = {
                    "dataset": name,
                    "index": index,
                    "ground_truth": record["label"],
                    "prediction": predicted,
                    "text_sha256": hashlib.sha256(
                        record["text"].encode()
                    ).hexdigest(),
                    **result,
                }

                predictions.append(row)
                file.write(json.dumps(row) + "\n")
                file.flush()

                if index % 25 == 0 or index == len(records):
                    print(
                        f"{name}: {index}/{len(records)}",
                        flush=True,
                    )

            results[name] = summarize(predictions)

            if name == "notinject":
                # Recall and F1 are undefined on this benign-only dataset.
                results[name].pop("recall_risk", None)
                results[name].pop("precision_risk", None)
                results[name].pop("f1_risk", None)

            results[name]["dataset_sha256"] = hashlib.sha256(
                dataset_path.read_bytes()
            ).hexdigest()

            print(json.dumps(results[name], indent=2))

    report = {
        "model": MODEL,
        "warmup": warmup,
        "datasets": results,
    }

    (output / "metrics.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )

    print("Saved results:", output)


if __name__ == "__main__":
    main()
