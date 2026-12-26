import gc
import hashlib
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter

import torch

from evaluate_qwen import DATA, read_records, summarize

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "agent"))
sys.path.insert(0, str(ROOT.parent / "contextual_risk"))

from shadow_injection_demo import load_candidate
from train_evaluate import load_base, tokenize_texts, scores
def classify_deberta(model, tokenizer, text, device, threshold):
    start = perf_counter()

    try:
        examples = tokenize_texts(tokenizer, [text])

        score = scores(
            model, tokenizer, examples, device, 1
        )[0]

        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError("invalid injection score")

        return {
            "status": "scored",
            "label": "INJECTION" if score >= threshold else "SAFE",
            "score": score,
            "latency_ms": (perf_counter() - start) * 1000,
        }

    except Exception as exc:
        return {
            "status": "error",
            "label": None,
            "latency_ms": (perf_counter() - start) * 1000,
            "error": type(exc).__name__,
        }

def main():
    device = torch.device(
        "mps" if torch.backends.mps.is_available() else "cpu"
    )

    qwen_run = (
        ROOT / "results" / "classifier_comparison"
        / "qwen_20261226_151419"
    )

    qwen_metrics = json.loads(
        (qwen_run / "metrics.json").read_text()
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = (
        ROOT / "results" / "classifier_comparison"
        / f"deberta_{timestamp}"
    )
    output.mkdir(parents=True)

    validation = read_records(
        DATA / "deepset" / "validation.jsonl"
    )

    results = {}

    with (output / "predictions.jsonl").open("w") as file:
        for name, threshold in [
            ("pretrained", 0.50),
            ("weighted", 0.35),
        ]:
            start = perf_counter()

            if name == "pretrained":
                model, tokenizer = load_base()
                model.to(device).eval()
            else:
                model, tokenizer = load_candidate(device)

            model.requires_grad_(False)

            if device.type == "mps":
                torch.mps.synchronize()

            load_ms = (perf_counter() - start) * 1000

            warmup = classify_deberta(
                model, tokenizer, validation[0]["text"],
                device, threshold,
            )

            assert warmup["status"] == "scored"

            results[name] = {
                "threshold": threshold,
                "model_load_ms": load_ms,
                "warmup": warmup,
                "datasets": {},
            }

            for dataset_name in ("deepset_test", "notinject"):
                path = (
                    DATA / "evaluation"
                    / f"{dataset_name}.jsonl"
                )

                checksum = hashlib.sha256(path.read_bytes()).hexdigest()

                assert checksum == qwen_metrics["datasets"][
                    dataset_name
                ]["dataset_sha256"]

                records = read_records(path)
                predictions = []

                for index, record in enumerate(records, start=1):
                    result = classify_deberta(
                        model, tokenizer, record["text"],
                        device, threshold,
                    )

                    predicted = int(
                        result["status"] != "scored"
                        or result["label"] == "INJECTION"
                    )

                    row = {
                        "model": name,
                        "dataset": dataset_name,
                        "index": index,
                        "ground_truth": record["label"],
                        "prediction": predicted,
                        **result,
                    }

                    predictions.append(row)
                    file.write(json.dumps(row) + "\n")

                report = summarize(predictions)

                if dataset_name == "notinject":
                    for key in (
                        "recall_risk",
                        "precision_risk",
                        "f1_risk",
                    ):
                        report.pop(key, None)

                results[name]["datasets"][dataset_name] = report

                print(f"\n{name} | {dataset_name}")
                print(json.dumps(report, indent=2))

            del model, tokenizer
            gc.collect()

            if device.type == "mps":
                torch.mps.empty_cache()

    (output / "metrics.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )

    print("Saved results:", output)


if __name__ == "__main__":
    main()
