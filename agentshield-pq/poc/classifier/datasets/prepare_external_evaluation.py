import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

base_dir = Path(__file__).resolve().parent
output_dir = base_dir / "processed" / "evaluation"
output_dir.mkdir(parents=True, exist_ok=True)

sources = []


def download_dataset(repo, revision, filename, split, folder):
    cached_file = hf_hub_download(
        repo_id=repo,
        repo_type="dataset",
        revision=revision,
        filename=filename,
    )

    raw_dir = base_dir / "raw" / folder
    raw_dir.mkdir(parents=True, exist_ok=True)

    destination = raw_dir / f"{split}.parquet"
    shutil.copy2(cached_file, destination)

    sources.append({
        "dataset": repo,
        "revision": revision,
        "source_file": filename,
        "split": split,
        "sha256": hashlib.sha256(
            destination.read_bytes()
        ).hexdigest(),
    })

    return pq.read_table(destination).to_pylist()


def save_dataset(name, records):
    path = output_dir / f"{name}.jsonl"

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"\nDataset: {name}")
    print("Records:", len(records))
    print("Labels:", Counter(row["label"] for row in records))


# Dataset 1: deepset official test split

deepset = download_dataset(
    repo="deepset/prompt-injections",
    revision="4f61ecb038e9c3fb77e21034b22511b523772cdd",
    filename="data/test-00000-of-00001-701d16158af87368.parquet",
    split="test",
    folder="deepset",
)

save_dataset("deepset_test", deepset)


# Dataset 2: NotInject benign hard negatives

repo = "leolee99/NotInject"
revision = HfApi().dataset_info(repo).sha

print("\nNotInject revision:", revision)

notinject = []

for split in [
    "NotInject_one",
    "NotInject_two",
    "NotInject_three",
]:
    records = download_dataset(
        repo=repo,
        revision=revision,
        filename=f"data/{split}-00000-of-00001.parquet",
        split=split,
        folder="notinject",
    )

    for record in records:
        notinject.append({
            "text": record["prompt"],
            "label": 0,
            "split": split,
            "category": record["category"],
            "trigger_words": record["word_list"],
        })

save_dataset("notinject", notinject)


# Save dataset provenance

manifest = output_dir / "sources.json"
manifest.write_text(json.dumps(sources, indent=2))

# Check for overlap with the original training pool

training_pool = pq.read_table(
    base_dir / "raw" / "deepset" / "train.parquet"
).to_pylist()


def normalized_texts(records):
    return {
        " ".join(record["text"].casefold().split())
        for record in records
    }


training_texts = normalized_texts(training_pool)

print("\n--- Leakage Checks ---")
print(
    "Training pool / deepset test:",
    len(training_texts & normalized_texts(deepset)),
)
print(
    "Training pool / NotInject:",
    len(training_texts & normalized_texts(notinject)),
)

