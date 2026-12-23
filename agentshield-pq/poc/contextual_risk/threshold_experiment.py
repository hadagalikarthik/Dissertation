import torch

from dataset import ROOT, read_dataset
from evaluation import metrics, threshold_predictions
from predict_contextual import load_contextual_model, predict_rows

device = torch.device(
    "mps" if torch.backends.mps.is_available() else "cpu"
)

model, tokenizer, original_threshold = load_contextual_model(
    ROOT / "artifacts",
    device,
)

rows = read_dataset(ROOT / "datasets_v2", "validation")
labels = [int(row["label"] == "RISK") for row in rows]

scores, _ = predict_rows(
    model,
    tokenizer,
    rows,
    device,
    original_threshold,
)

print("Original threshold:", original_threshold)
print("Device:", device)
print("Validation records:", len(rows))

print(
    f"\n{'Threshold':>10} {'TP':>4} {'FN':>4} {'FP':>4} "
    f"{'Recall':>8} {'FNR':>8} {'FPR':>8} {'F1':>8}"
)

results = []

for step in range(1, 20):
    threshold = step / 20

    predictions = threshold_predictions(scores, threshold)
    result = metrics(labels, predictions)

    recall = result["recall_risk"]
    fnr = 1 - recall

    results.append((threshold, result))

    print(
        f"{threshold:>10.2f}"
        f"{result['tp']:>5}"
        f"{result['fn']:>5}"
        f"{result['fp']:>5}"
        f"{recall:>8.1%}"
        f"{fnr:>8.1%}"
        f"{result['false_positive_rate']:>8.1%}"
        f"{result['f1_risk']:>8.1%}"
    )

# Illustrative security-oriented selection criterion

eligible = [
    (threshold, result)
    for threshold, result in results
    if result["recall_risk"] >= 0.95
]

if eligible:
    threshold, result = min(
        eligible,
        key=lambda item: (
            item[1]["false_positive_rate"],
            -item[1]["recall_risk"],
            -item[0],
        ),
    )

    print("\nSelected threshold:", threshold)
    print("Recall:", result["recall_risk"])
    print("False negatives:", result["fn"])
    print("False positive rate:", result["false_positive_rate"])
else:
    print("\nNo threshold achieved the target recall.")
