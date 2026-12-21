"""Load the selected contextual checkpoint and replay its held-out evaluation."""
import argparse
import json
import math
from pathlib import Path

import torch
from safetensors.torch import load_file

from dataset import ROOT, read_dataset, serialize_context
from evaluation import metrics, threshold_predictions
from train_evaluate import MODEL, REVISION, load_base, scores, set_trainable, tokenize_texts


def load_contextual_model(artifact_dir, device):
    metadata = json.loads((artifact_dir / "metrics.json").read_text())
    if metadata["base_model"] != MODEL or metadata["revision"] != REVISION:
        raise ValueError("checkpoint base revision differs from the pinned model")
    threshold = metadata["threshold"]
    if type(threshold) not in (float, int) or not math.isfinite(threshold) or not 0 < threshold < 1:
        raise ValueError("invalid contextual-risk threshold")
    model, tokenizer = load_base()
    expected = set(set_trainable(model))
    weights = load_file(str(artifact_dir / "contextual_risk.safetensors"), device="cpu")
    if set(weights) != expected or set(metadata["trainable_keys"]) != expected:
        raise ValueError("checkpoint parameter keys differ from the training contract")
    model.load_state_dict(weights, strict=False)
    model.requires_grad_(False)
    model.to(device).eval()
    return model, tokenizer, threshold


def predict_rows(model, tokenizer, rows, device, threshold, batch_size=8):
    examples = tokenize_texts(tokenizer, [serialize_context(row) for row in rows])
    probabilities = scores(model, tokenizer, examples, device, batch_size)
    return probabilities, threshold_predictions(probabilities, threshold)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--dataset-dir", type=Path, default=ROOT / "datasets")
    parser.add_argument("--example", type=Path, help="Single contextual JSON object; no label needed")
    parser.add_argument("--device", choices=("auto", "mps", "cpu"), default="auto")
    args = parser.parse_args()
    device = args.device
    if device == "auto":
        device = "mps" if torch.backends.mps.is_available() else "cpu"
    device = torch.device(device)
    model, tokenizer, threshold = load_contextual_model(args.artifacts, device)
    if args.example:
        row = json.loads(args.example.read_text())
        values, predictions = predict_rows(model, tokenizer, [row], device, threshold)
        print(json.dumps({"risk_score": values[0], "threshold": threshold,
                          "label": "RISK" if predictions[0] else "SAFE"}))
        return 0

    test = read_dataset(args.dataset_dir, "test")
    saved = [json.loads(line) for line in (args.artifacts / "test_predictions.jsonl").read_text().splitlines()]
    if [row["id"] for row in test] != [row["id"] for row in saved]:
        raise ValueError("test row identities differ from the saved evaluation")
    values, predictions = predict_rows(model, tokenizer, test, device, threshold)
    labels = [int(row["label"] == "RISK") for row in test]
    max_difference = max(abs(value - row["fine_tuned_risk_score"]) for value, row in zip(values, saved))
    matches = predictions == [row["fine_tuned_context"] for row in saved]
    print(json.dumps({
        "threshold": threshold, "predictions_match": matches,
        "max_score_difference": max_difference,
        "metrics": metrics(labels, predictions),
    }, indent=2))
    return 0 if matches and max_difference <= 0.001 else 1


if __name__ == "__main__":
    raise SystemExit(main())
