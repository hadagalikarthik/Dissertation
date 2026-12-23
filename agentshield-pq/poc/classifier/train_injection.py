import argparse
import json
import random
import sys
from pathlib import Path

import torch
from torch.nn import functional as F
from safetensors.torch import save_file

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT.parent / "contextual_risk"))

from train_evaluate import (
    MODEL,
    REVISION,
    SEED,
    load_base,
    set_trainable,
    trainable_state,
    tokenize_texts,
    batch_to_device,
    scores,
)

from train_recall_utility import (
    rank_result,
    select_threshold,
)

BATCH_SIZE = 8
EPOCHS = 3


def read_records(split):
    path = (
        ROOT / "datasets" / "processed"
        / "deepset" / f"{split}.jsonl"
    )

    return [
        json.loads(line)
        for line in path.read_text().splitlines()
    ]


def fits_model(tokenizer, text):
    return len(
        tokenizer(
            text,
            truncation=False,
            add_special_tokens=True,
        )["input_ids"]
    ) <= 512
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--injection-weight",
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

    assert model.config.id2label[0] == "SAFE"
    assert model.config.id2label[1] == "INJECTION"

    parameters = set_trainable(model)

    optimizer = torch.optim.AdamW(
        parameters.values(),
        lr=1e-4,
        weight_decay=0.01,
    )

    weights = torch.tensor(
        [1.0, args.injection_weight],
        device=device,
    )

    raw_train = read_records("train")
    validation = read_records("validation")

    train = [
        row for row in raw_train
        if fits_model(tokenizer, row["text"])
    ]

    validation_indices = [
        i for i, row in enumerate(validation)
        if fits_model(tokenizer, row["text"])
    ]

    train_examples = tokenize_texts(
        tokenizer, [row["text"] for row in train]
    )

    validation_examples = tokenize_texts(
        tokenizer,
        [validation[i]["text"] for i in validation_indices],
    )

    validation_labels = [
        row["label"] for row in validation
    ]

    print("Device:", device)
    print("Class weights:", weights.tolist())
    print("Usable training records:", len(train))
    print("Excluded training records:", len(raw_train) - len(train))
    print(
        "Overlength validation records:",
        len(validation) - len(validation_indices),
    )
    best_rank = None
    best_state = None
    best_result = None
    history = []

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
                [train[i]["label"] for i in indices],
                device=device,
            )

            optimizer.zero_grad(set_to_none=True)

            loss = F.cross_entropy(
                model(**batch).logits,
                labels,
                weight=weights,
            )

            loss.backward()
            torch.nn.utils.clip_grad_norm_(parameters.values(), 1.0)
            optimizer.step()

            batch_weight = weights[labels].sum().item()
            total_loss += loss.item() * batch_weight
            total_weight += batch_weight

        # Overlength inputs receive a fail-closed decision.
        probabilities = [1.0] * len(validation)

        valid_scores = scores(
            model,
            tokenizer,
            validation_examples,
            device,
            BATCH_SIZE,
        )

        for index, value in zip(validation_indices, valid_scores):
            probabilities[index] = value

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
    output = ROOT / "artifacts" / f"weight_{args.injection_weight:g}"
    output.mkdir(parents=True, exist_ok=True)

    save_file(best_state, str(output / "injection.safetensors"))

    metadata = {
        "base_model": MODEL,
        "revision": REVISION,
        "seed": SEED,
        "trainable_keys": list(best_state),
        "injection_weight": args.injection_weight,
        "threshold": best_result["threshold"],
        "selected": best_result,
        "history": history,
    }

    (output / "metrics.json").write_text(
        json.dumps(metadata, indent=2) + "\n"
    )

    print("\nSelected configuration:")
    print(json.dumps(best_result, indent=2))


if __name__ == "__main__":
    main()
