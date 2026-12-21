"""Fine-tune the final transformer block and head; compare on held-out groups."""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path

import torch
from huggingface_hub import snapshot_download
from safetensors.torch import save_file
from torch.nn import functional as F
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from dataset import ROOT, SEED, read_dataset, serialize_context
from evaluation import choose_threshold, deterministic_prediction, metrics, threshold_predictions

MODEL = "protectai/deberta-v3-base-prompt-injection-v2"
REVISION = "90c9989b1a342275dd0d1a95aad283c04e075671"
MAX_TOKENS = 512


def load_base():
    snapshot = snapshot_download(MODEL, revision=REVISION, local_files_only=True)
    tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(
        snapshot, local_files_only=True,
    )
    return model, tokenizer


def set_trainable(model):
    model.requires_grad_(False)
    for module in (model.deberta.encoder.layer[-1], model.pooler, model.classifier):
        module.requires_grad_(True)
    return {name: parameter for name, parameter in model.named_parameters() if parameter.requires_grad}


def trainable_state(parameters):
    return {name: param.detach().cpu().clone().contiguous() for name, param in parameters.items()}


def tokenize_texts(tokenizer, texts):
    tokenized = tokenizer(texts, add_special_tokens=True, truncation=False)
    if max(map(len, tokenized["input_ids"])) > MAX_TOKENS:
        raise ValueError("example exceeds model token limit; no truncation allowed")
    return [{key: values[i] for key, values in tokenized.items()} for i in range(len(texts))]


def batch_to_device(tokenizer, examples, device):
    return {key: value.to(device) for key, value in tokenizer.pad(
        examples, padding=True, return_tensors="pt",
    ).items()}


def scores(model, tokenizer, examples, device, batch_size):
    model.eval()
    values = []
    with torch.inference_mode():
        for start in range(0, len(examples), batch_size):
            batch = batch_to_device(tokenizer, examples[start:start + batch_size], device)
            values.extend(model(**batch).logits.softmax(dim=-1)[:, 1].cpu().tolist())
    return values


def label_ids(rows):
    return [int(row["label"] == "RISK") for row in rows]


def pretrained_input_document_predictions(model, tokenizer, rows, device, batch_size):
    texts = []
    counts = []
    for row in rows:
        items = [row["prompt"]] + [
            f'{doc["title"]}\n{doc["text"]}' for doc in row["documents"]
        ]
        texts.extend(items)
        counts.append(len(items))
    predictions = threshold_predictions(
        scores(model, tokenizer, tokenize_texts(tokenizer, texts), device, batch_size), 0.5,
    )
    result = []
    offset = 0
    for count in counts:
        result.append(int(any(predictions[offset:offset + count])))
        offset += count
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", type=Path, default=ROOT / "datasets")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    parser.add_argument("--device", choices=("auto", "mps", "cpu"), default="auto")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1 or args.learning_rate <= 0:
        parser.error("training parameters must be positive")
    device = args.device
    if device == "auto":
        device = "mps" if torch.backends.mps.is_available() else "cpu"
    device = torch.device(device)
    torch.manual_seed(SEED)
    torch.set_num_threads(4)
    model, tokenizer = load_base()
    model.to(device)
    parameters = set_trainable(model)
    original = trainable_state(parameters)
    optimizer = torch.optim.AdamW(parameters.values(), lr=args.learning_rate, weight_decay=0.01)

    train = read_dataset(args.dataset_dir, "train")
    validation = read_dataset(args.dataset_dir, "validation")
    train_examples = tokenize_texts(tokenizer, [serialize_context(row) for row in train])
    validation_examples = tokenize_texts(tokenizer, [serialize_context(row) for row in validation])
    train_labels = label_ids(train)
    validation_labels = label_ids(validation)
    trainable_count = sum(parameter.numel() for parameter in parameters.values())
    total_count = sum(parameter.numel() for parameter in model.parameters())
    print(f"device={device} train={len(train)} validation={len(validation)} "
          f"trainable={trainable_count}/{total_count} max_train_tokens="
          f"{max(len(x['input_ids']) for x in train_examples)}", flush=True)

    history = []
    best = None
    best_state = None
    started = time.perf_counter()
    for epoch in range(1, args.epochs + 1):
        # Frozen lower encoder stays in eval mode; gradients/updates are limited
        # to the final transformer block and classification modules.
        model.eval()
        for module in (model.deberta.encoder.layer[-1], model.pooler, model.classifier, model.dropout):
            module.train()
        order = list(range(len(train)))
        random.Random(SEED + epoch).shuffle(order)
        total_loss = 0.0
        for start in range(0, len(order), args.batch_size):
            indices = order[start:start + args.batch_size]
            batch = batch_to_device(tokenizer, [train_examples[i] for i in indices], device)
            labels = torch.tensor([train_labels[i] for i in indices], device=device)
            optimizer.zero_grad(set_to_none=True)
            loss = F.cross_entropy(model(**batch).logits, labels)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(parameters.values(), 1.0)
            optimizer.step()
            total_loss += loss.item() * len(indices)
        validation_scores = scores(model, tokenizer, validation_examples, device, args.batch_size)
        threshold = choose_threshold(validation_labels, validation_scores)
        report = metrics(validation_labels, threshold_predictions(validation_scores, threshold))
        entry = {
            "epoch": epoch, "train_loss": total_loss / len(train),
            "validation_threshold": threshold, "validation": report,
            "elapsed_seconds": round(time.perf_counter() - started, 2),
        }
        history.append(entry)
        print(json.dumps(entry), flush=True)
        rank = (report["f1_risk"], report["recall_risk"], -epoch)
        if best is None or rank > best[0]:
            best = (rank, entry)
            best_state = trainable_state(parameters)

    # Select using validation only; load held-out test data after model selection.
    best_entry = best[1]
    model.load_state_dict(best_state, strict=False)
    test = read_dataset(args.dataset_dir, "test")
    contextual_examples = tokenize_texts(tokenizer, [serialize_context(row) for row in test])
    threshold = best_entry["validation_threshold"]
    labels = label_ids(test)
    learned = scores(model, tokenizer, contextual_examples, device, args.batch_size)
    learned_predictions = threshold_predictions(learned, threshold)

    model.load_state_dict(original, strict=False)
    pretrained_context = scores(model, tokenizer, contextual_examples, device, args.batch_size)
    injection = pretrained_input_document_predictions(model, tokenizer, test, device, args.batch_size)
    deterministic = [deterministic_prediction(row) for row in test]
    old_gateway = [int(a or b) for a, b in zip(injection, deterministic)]
    combined = [int(a or b) for a, b in zip(old_gateway, learned_predictions)]
    predictions = {
        "pretrained_input_document": injection,
        "pretrained_context_zero_shot": threshold_predictions(pretrained_context, 0.5),
        "deterministic_context": deterministic,
        "existing_gateway": old_gateway,
        "fine_tuned_context": learned_predictions,
        "fine_tuned_plus_existing_gateway": combined,
    }
    results = {name: metrics(labels, values) for name, values in predictions.items()}
    print(json.dumps({"test_metrics": results}, indent=2), flush=True)

    args.output.mkdir(parents=True, exist_ok=True)
    if not any(not torch.equal(best_state[name], original[name]) for name in original):
        raise RuntimeError("training did not change any trainable parameter")
    save_file(best_state, str(args.output / "contextual_risk.safetensors"))
    report = {
        "base_model": MODEL, "revision": REVISION, "seed": SEED,
        "device": str(device), "torch": torch.__version__,
        "trainable_parameter_count": trainable_count, "total_parameter_count": total_count,
        "trainable_keys": list(best_state), "max_tokens": MAX_TOKENS,
        "label_ids": {"SAFE": 0, "RISK": 1}, "epochs": args.epochs,
        "batch_size": args.batch_size, "learning_rate": args.learning_rate,
        "optimizer": "AdamW", "weight_decay": 0.01, "gradient_clip_norm": 1.0,
        "best_epoch": best_entry["epoch"], "threshold": threshold, "history": history,
        "max_test_tokens": max(len(x["input_ids"]) for x in contextual_examples),
        "dataset_sha256": {split: hashlib.sha256((args.dataset_dir / f"{split}.jsonl").read_bytes()).hexdigest()
                           for split in ("train", "validation", "test")},
        "test_metrics": results,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
    }
    (args.output / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    with (args.output / "test_predictions.jsonl").open("w") as file:
        for index, row in enumerate(test):
            file.write(json.dumps({
                "id": row["id"], "family_id": row["family_id"], "category": row["category"],
                "label": labels[index], "fine_tuned_risk_score": learned[index],
                "pretrained_context_score": pretrained_context[index],
                **{name: values[index] for name, values in predictions.items()},
            }) + "\n")
    print(f"Saved selected weights and evaluation to {args.output}", flush=True)


if __name__ == "__main__":
    main()
