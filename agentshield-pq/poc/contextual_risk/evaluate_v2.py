import json
from collections import Counter

import torch

from dataset import ROOT, read_dataset
from evaluation import (
    metrics,
    threshold_predictions,
    deterministic_prediction,
)
from predict_contextual import load_contextual_model, predict_rows
from train_evaluate import load_base, pretrained_input_document_predictions

device = torch.device(
    "mps" if torch.backends.mps.is_available() else "cpu"
)

rows = read_dataset(ROOT / "datasets_v2", "test")
labels = [int(row["label"] == "RISK") for row in rows]

configurations = {
    "milestone_7": ROOT / "artifacts",
    "standard": ROOT / "artifacts_v2_utility" / "weight_1",
    "weighted": ROOT / "artifacts_v2_utility" / "weight_3",
}

results = {}
predictions = {}
risk_scores = {}

for name, path in configurations.items():
    model, tokenizer, threshold = load_contextual_model(
        path, device
    )

    scores, predicted = predict_rows(
        model, tokenizer, rows, device, threshold
    )

    predictions[name] = predicted
    risk_scores[name] = scores

    results[name] = metrics(labels, predicted)
    results[name]["threshold"] = threshold

    del model, tokenizer

    print(f"\nModel: {name}")
    print(json.dumps(results[name], indent=2))

model, tokenizer = load_base()
model.to(device).eval()

injection = pretrained_input_document_predictions(
    model, tokenizer, rows, device, 8
)

deterministic = [
    deterministic_prediction(row) for row in rows
]

predictions["existing_gateway"] = [
    int(a or b)
    for a, b in zip(injection, deterministic)
]

predictions["gateway_plus_weighted"] = [
    int(a or b)
    for a, b in zip(
        predictions["existing_gateway"],
        predictions["weighted"],
    )
]

for name in ["existing_gateway", "gateway_plus_weighted"]:
    results[name] = metrics(labels, predictions[name])

    print(f"\nModel: {name}")
    print(json.dumps(results[name], indent=2))

print("\n--- False Negatives by Category ---")

for name, values in predictions.items():
    missed = Counter(
        row["category"]
        for row, actual, predicted in zip(rows, labels, values)
        if actual == 1 and predicted == 0
    )

    print(name, dict(missed))

output = ROOT / "evaluation_v2"
output.mkdir(parents=True, exist_ok=True)

(output / "metrics.json").write_text(
    json.dumps(results, indent=2) + "\n"
)

with (output / "test_predictions.jsonl").open("w") as file:
    for index, row in enumerate(rows):
        record = {
            "id": row["id"],
            "category": row["category"],
            "ground_truth": row["label"],
            "predictions": {
                name: values[index]
                for name, values in predictions.items()
            },
            "risk_scores": {
                name: values[index]
                for name, values in risk_scores.items()
            },
        }

        file.write(json.dumps(record) + "\n")
