import json
from collections import Counter
from pathlib import Path

import torch

from classifier_smoke import load_classifier, classify_text

device = torch.device(
    "mps" if torch.backends.mps.is_available() else "cpu"
)

classifier = load_classifier(device)

dataset_dir = (
    Path(__file__).resolve().parent
    / "datasets" / "processed" / "deepset"
)

records = [
    json.loads(line)
    for line in (dataset_dir / "validation.jsonl")
    .read_text().splitlines()
]

confusion = Counter()
overlength = 0

for record in records:
    text = record["text"]
    actual = record["label"]

    token_count = len(
        classifier.tokenizer(
            text, truncation=False,
            add_special_tokens=True,
        )["input_ids"]
    )

    if token_count > 512:
        overlength += 1
        predicted = 1
    else:
        result = classify_text(classifier, text)
        predicted = int(result["label"] == "INJECTION")

    confusion[(actual, predicted)] += 1

tp = confusion[(1, 1)]
fn = confusion[(1, 0)]
fp = confusion[(0, 1)]
tn = confusion[(0, 0)]

print("Validation records:", len(records))
print("Overlength inputs:", overlength)
print("TP:", tp, "TN:", tn, "FP:", fp, "FN:", fn)
print("Recall:", tp / (tp + fn))
print("False negative rate:", fn / (tp + fn))
print("False positive rate:", fp / (fp + tn))
