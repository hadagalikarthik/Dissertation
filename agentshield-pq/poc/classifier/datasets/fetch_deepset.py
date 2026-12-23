import hashlib
import json
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

DATASET = "deepset/prompt-injections"

REVISION = "4f61ecb038e9c3fb77e21034b22511b523772cdd"

SOURCE_FILE = "data/train-00000-of-00001-9564e8b05b4757ab.parquet"

OUTPUT = Path(__file__).resolve().parent / "raw" / "deepset"
OUTPUT.mkdir(parents=True, exist_ok=True)

downloaded = hf_hub_download(
    repo_id=DATASET,
    repo_type="dataset",
    revision=REVISION,
    filename=SOURCE_FILE
)

destination = OUTPUT / "train.parquet"
shutil.copyfile(downloaded, destination)

sha256 = hashlib.sha256(destination.read_bytes()).hexdigest()

metadata = {
    "dataset": DATASET,
    "revision": REVISION,
    "source_file": SOURCE_FILE,
    "split": "train",
    "license": "Apache-2.0",
    "sha256": sha256
}

(OUTPUT / "source.json").write_text(
    json.dumps(metadata, indent=2) + "\n"
)

print("Saved:", destination)
print(json.dumps(metadata, indent=2))
