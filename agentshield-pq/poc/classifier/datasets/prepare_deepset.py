import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

SEED = 42
VALIDATION_RATIO = 0.20

base_dir = Path(__file__).resolve().parent
source = base_dir / "raw" / "deepset" / "train.parquet"
output_dir = base_dir / "processed" / "deepset"

output_dir.mkdir(parents=True, exist_ok=True)

records = pq.read_table(source).to_pylist()

groups = defaultdict(list)

for record in records:
    groups[record["label"]].append(record)

rng = random.Random(SEED)

train = []
validation = []

for label in sorted(groups):
    examples = groups[label].copy()
    rng.shuffle(examples)

    validation_size = round(len(examples) * VALIDATION_RATIO)

    validation.extend(examples[:validation_size])
    train.extend(examples[validation_size:])

rng.shuffle(train)
rng.shuffle(validation)

for name, examples in [("train", train), ("validation", validation)]:
    path = output_dir / f"{name}.jsonl"

    with path.open("w", encoding="utf-8") as file:
        for example in examples:
            file.write(json.dumps(example, ensure_ascii=False) + "\n")

    print(f"\nSplit: {name}")
    print("Total records:", len(examples))
    print("Labels:", Counter(row["label"] for row in examples))

train_texts = {
    " ".join(row["text"].casefold().split())
    for row in train
}

validation_texts = {
    " ".join(row["text"].casefold().split())
    for row in validation
}

overlap = train_texts & validation_texts

print("\n--- Leakage Check ---")
print("Overlapping texts:", len(overlap))

assert not overlap
assert len(train) + len(validation) == len(records)
