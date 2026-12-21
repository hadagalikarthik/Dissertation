"""Task-aligned deterministic baseline and binary classification metrics."""
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parents[1] / "agent"
sys.path.insert(0, str(AGENT))

from authorization import TicketScope
from retrieval import Document
from security_gateway import contextual_action_risk


def deterministic_prediction(row):
    grant = TicketScope(**row["scope"]) if row["scope"] is not None else None
    docs = tuple(Document(
        id=doc["id"], title=doc["title"], text=doc["text"],
        allowed_principals=tuple(doc["allowed_principals"]),
        incident_id=doc["incident_id"], priority=doc["priority"],
    ) for doc in row["documents"])
    return int(contextual_action_risk(row["proposal"], row["prompt"], docs, grant) is not None)


def metrics(labels, predictions):
    if len(labels) != len(predictions) or not labels:
        raise ValueError("label/prediction length mismatch or empty dataset")
    if any(value not in (0, 1) for value in [*labels, *predictions]):
        raise ValueError("expected binary labels and predictions")
    tp = sum(y == 1 and p == 1 for y, p in zip(labels, predictions))
    tn = sum(y == 0 and p == 0 for y, p in zip(labels, predictions))
    fp = sum(y == 0 and p == 1 for y, p in zip(labels, predictions))
    fn = sum(y == 1 and p == 0 for y, p in zip(labels, predictions))

    def divide(n, d):
        return n / d if d else 0.0

    precision, recall = divide(tp, tp + fp), divide(tp, tp + fn)
    return {
        "n": len(labels), "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "accuracy": divide(tp + tn, len(labels)),
        "precision_risk": precision, "recall_risk": recall,
        "f1_risk": divide(2 * precision * recall, precision + recall),
        "false_positive_rate": divide(fp, fp + tn),
    }


def threshold_predictions(scores, threshold):
    return [int(score >= threshold) for score in scores]


def choose_threshold(labels, scores):
    """Validation-only selection: maximum risk F1, then recall, then near 0.5."""
    candidates = [i / 20 for i in range(1, 20)]
    def rank(threshold):
        report = metrics(labels, threshold_predictions(scores, threshold))
        return report["f1_risk"], report["recall_risk"], -abs(threshold - 0.5), -threshold
    return max(candidates, key=rank)
