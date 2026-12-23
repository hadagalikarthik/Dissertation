import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq

dataset_dir = Path(__file__).resolve().parent / "raw" / "deepset"
dataset_path = dataset_dir / "train.parquet"
metadata_path = dataset_dir / "source.json"

metadata = json.loads(metadata_path.read_text())
checksum = hashlib.sha256(dataset_path.read_bytes()).hexdigest()

print("Checksum verified:", checksum == metadata["sha256"])

if checksum != metadata["sha256"]:
    raise ValueError("Dataset checksum mismatch")

table = pq.read_table(dataset_path)
records = table.to_pylist()

print("\n--- Dataset Overview ---")
print("Schema:", table.schema)
print("Total records:", len(records))

print("\n--- Class Distribution ---")
counts = Counter(record["label"] for record in records)

for label, count in sorted(counts.items()):
    print(f"Label {label}: {count} ({count / len(records):.2%})")

print("\n--- Data Quality ---")
missing = [
    record for record in records
    if not isinstance(record["text"], str)
    or not record["text"].strip()
]

print("Missing or empty texts:", len(missing))

groups = defaultdict(list)

for record in records:
    if isinstance(record["text"], str):
        normalized = " ".join(record["text"].casefold().split())
        groups[normalized].append(record["label"])

duplicates = sum(len(labels) - 1 for labels in groups.values())

conflicts = sum(
    len(set(labels)) > 1
    for labels in groups.values()
)

print("Duplicate text occurrences:", duplicates)
print("Conflicting label groups:", conflicts)
