import json
from pathlib import Path

import torch
from safetensors.torch import load_file

from train_injection import fits_model
from train_evaluate import (
    MODEL, REVISION, load_base, set_trainable,
    tokenize_texts, scores,
)
from evaluation import metrics

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "datasets" / "processed" / "evaluation"

device = torch.device(
    "mps" if torch.backends.mps.is_available() else "cpu"
)

datasets = {}

for name in ["deepset_test", "notinject"]:
    datasets[name] = [
        json.loads(line)
        for line in (DATA / f"{name}.jsonl")
        .read_text().splitlines()
    ]

configurations = {
    "pretrained": (None, 0.50),
    "standard": (ROOT / "artifacts" / "weight_1", 0.09),
    "weighted": (ROOT / "artifacts" / "weight_3", 0.35),
}

results = {}
for name, (path, threshold) in configurations.items():
    model, tokenizer = load_base()

    if path is not None:
        metadata = json.loads(
            (path / "metrics.json").read_text()
        )

        assert metadata["base_model"] == MODEL
        assert metadata["revision"] == REVISION
        assert metadata["threshold"] == threshold

        weights = load_file(
            str(path / "injection.safetensors")
        )

        assert set(weights) == set(set_trainable(model))

        model.load_state_dict(weights, strict=False)

    model.requires_grad_(False)
    model.to(device).eval()

    results[name] = {}

    for dataset_name, rows in datasets.items():
        labels = [row["label"] for row in rows]

        valid_indices = [
            i for i, row in enumerate(rows)
            if fits_model(tokenizer, row["text"])
        ]

        examples = tokenize_texts(
            tokenizer,
            [rows[i]["text"] for i in valid_indices],
        )

        risk_scores = scores(
            model, tokenizer, examples, device, 8
        )

        # Existing policy blocks overlength inputs.
        predictions = [1] * len(rows)

        for index, score in zip(valid_indices, risk_scores):
            predictions[index] = int(score >= threshold)

        report = metrics(labels, predictions)
        report["threshold"] = threshold
        report["overlength"] = len(rows) - len(valid_indices)

        if dataset_name == "notinject":
            report = {
                "n": len(rows),
                "tn": report["tn"],
                "fp": report["fp"],
                "false_positive_rate": report["false_positive_rate"],
                "threshold": threshold,
                "overlength": report["overlength"],
            }

        results[name][dataset_name] = report

        print(f"\nModel: {name}")
        print("Dataset:", dataset_name)
        print(json.dumps(report, indent=2))

    del model, tokenizer


output = ROOT / "evaluation"
output.mkdir(parents=True, exist_ok=True)

(output / "metrics.json").write_text(
    json.dumps(results, indent=2) + "\n"
)
