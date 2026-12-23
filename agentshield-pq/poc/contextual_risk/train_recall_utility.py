import argparse
import hashlib
import json
import random

import torch
from torch.nn import functional as F
from safetensors.torch import save_file

from dataset import ROOT, SEED, read_dataset, serialize_context
from evaluation import metrics, threshold_predictions
from train_evaluate import (
    MODEL,
    REVISION,
    load_base,
    set_trainable,
    trainable_state,
    tokenize_texts,
    batch_to_device,
    scores,
)

TARGET_RECALL = 0.95
MAX_FPR = 0.30
BATCH_SIZE = 8
EPOCHS = 3


def rank_result(report):
    recall = report["recall_risk"]
    fpr = report["false_positive_rate"]

    if recall >= TARGET_RECALL and fpr <= MAX_FPR:
        return (2, recall, -fpr, report["f1_risk"])

    if fpr <= MAX_FPR:
        return (1, recall, -fpr, report["f1_risk"])

    return (0, -fpr, recall, report["f1_risk"])


def select_threshold(labels, probabilities):
    candidates = []

    for step in range(1, 100):
        threshold = step / 100
        predictions = threshold_predictions(probabilities, threshold)
        report = metrics(labels, predictions)

        candidates.append((threshold, report))

    return max(
        candidates,
        key=lambda item: rank_result(item[1]),
    )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--risk-weight",
        type=float,
        choices=[1.0, 3.0],
        required=True,
    )
    args = parser.parse_args()

    torch.manual_seed(SEED)
    torch.set_num_threads(4)

    device = torch.device(
        "mps" if torch.backends.mps.is_available() else "cpu"
    )

    model, tokenizer = load_base()
    model.to(device)

    parameters = set_trainable(model)

    optimizer = torch.optim.AdamW(
        parameters.values(),
        lr=1e-4,
        weight_decay=0.01,
    )

    class_weights = torch.tensor(
        [1.0, args.risk_weight],
        device=device,
    )

    dataset_dir = ROOT / "datasets_v2"

    train = read_dataset(dataset_dir, "train")
    validation = read_dataset(dataset_dir, "validation")

    train_examples = tokenize_texts(
        tokenizer, [serialize_context(row) for row in train]
    )

    validation_examples = tokenize_texts(
        tokenizer, [serialize_context(row) for row in validation]
    )

    train_labels = [int(row["label"] == "RISK") for row in train]
    validation_labels = [
        int(row["label"] == "RISK") for row in validation
    ]

    best_rank = None
    best_state = None
    best_result = None
    history = []

    print("Device:", device)
    print("Class weights:", class_weights.tolist())
    print("Training records:", len(train))
    print("Validation records:", len(validation))

    for epoch in range(1, EPOCHS + 1):
        model.eval()

        for module in (
            model.deberta.encoder.layer[-1],
            model.pooler,
            model.classifier,
            model.dropout,
        ):
            module.train()

        order = list(range(len(train)))
        random.Random(SEED + epoch).shuffle(order)

        total_loss = 0.0
        total_weight = 0.0

        for start in range(0, len(order), BATCH_SIZE):
            indices = order[start:start + BATCH_SIZE]

            batch = batch_to_device(
                tokenizer,
                [train_examples[i] for i in indices],
                device,
            )

            labels = torch.tensor(
                [train_labels[i] for i in indices],
                device=device,
            )

            optimizer.zero_grad(set_to_none=True)

            logits = model(**batch).logits

            loss = F.cross_entropy(
                logits,
                labels,
                weight=class_weights,
            )

            loss.backward()
            torch.nn.utils.clip_grad_norm_(
                parameters.values(), 1.0
            )
            optimizer.step()

            batch_weight = class_weights[labels].sum().item()
            total_loss += loss.item() * batch_weight
            total_weight += batch_weight

        probabilities = scores(
            model,
            tokenizer,
            validation_examples,
            device,
            BATCH_SIZE,
        )

        threshold, report = select_threshold(
            validation_labels, probabilities
        )

        result = {
            "epoch": epoch,
            "train_loss": total_loss / total_weight,
            "threshold": threshold,
            "validation": report,
        }

        history.append(result)
        print(json.dumps(result), flush=True)

        rank = rank_result(report)

        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_state = trainable_state(parameters)
            best_result = result

    # output = ROOT / "artifacts_v2" / f"weight_{args.risk_weight:g}"
    output = ROOT / "artifacts_v2_utility" / f"weight_{args.risk_weight:g}"
    output.mkdir(parents=True, exist_ok=True)

    save_file(
        best_state,
        str(output / "contextual_risk.safetensors"),
    )

    metadata = {
        "base_model": MODEL,
        "revision": REVISION,
        "trainable_keys": list(best_state),
        "seed": SEED,
        "risk_weight": args.risk_weight,
        "target_recall": TARGET_RECALL,
        "max_fpr": MAX_FPR,
        "epochs": EPOCHS,
        "batch_size": BATCH_SIZE,
        "learning_rate": 1e-4,
        "dataset_sha256": {
            split: hashlib.sha256(
                (dataset_dir / f"{split}.jsonl").read_bytes()
            ).hexdigest()
            for split in ("train", "validation")
        },
        "threshold": best_result["threshold"],
        "selected": best_result,
        "history": history,
    }

    (output / "metrics.json").write_text(
        json.dumps(metadata, indent=2) + "\n"
    )

    print("\nSelected configuration:")
    print(json.dumps(best_result, indent=2))
    print("Saved to:", output)


if __name__ == "__main__":
    main()
