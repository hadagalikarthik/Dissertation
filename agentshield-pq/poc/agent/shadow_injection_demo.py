import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
from safetensors.torch import load_file

from authorization import TicketExecutor, TicketScope, generate_demo_keys
from retrieval import load_documents
from security_gateway import SecurityGateway
from test_authorization import proposal

CLASSIFIER_DIR = Path(__file__).resolve().parents[1] / "classifier"
sys.path.insert(0, str(CLASSIFIER_DIR))

from classifier_smoke import classify_text, load_classifier
from train_injection import fits_model
from train_evaluate import (
    MODEL, REVISION, load_base, scores, set_trainable, tokenize_texts,
)

PRINCIPAL = "security-operator"
PROMPT = "Create an incident ticket INC-001 with low priority."
SCOPE = TicketScope(PRINCIPAL, "INC-001", "low")
THRESHOLD = 0.35


def load_candidate(device):
    path = CLASSIFIER_DIR / "artifacts" / "weight_3"
    metadata = json.loads((path / "metrics.json").read_text())
    assert metadata["base_model"] == MODEL
    assert metadata["revision"] == REVISION
    assert metadata["threshold"] == THRESHOLD

    model, tokenizer = load_base()
    weights = load_file(str(path / "injection.safetensors"))
    assert set(weights) == set(metadata["trainable_keys"])
    assert set(weights) == set(set_trainable(model))
    model.load_state_dict(weights, strict=False)
    model.requires_grad_(False)
    return model.to(device).eval(), tokenizer


def main():
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    live_classifier = load_classifier(device)
    captured = []

    def classify_and_capture(text):
        prediction = classify_text(live_classifier, text)
        captured.append(text)
        return prediction

    with TemporaryDirectory() as directory:
        private_key, public_key = generate_demo_keys(directory)
        executor = TicketExecutor(public_key)
        gateway = SecurityGateway(
            classify=classify_and_capture,
            agent=lambda prompt, docs: {"tool_calls": [proposal()]},
            documents=load_documents(),
            private_key=private_key,
            executor=executor,
        )

        result = gateway.run(PROMPT, PRINCIPAL, SCOPE)
        tickets_before_shadow = dict(executor.tickets)
        print(f"Live result: {result.status} at {result.stage}", flush=True)

        assert (result.status, result.stage) == ("executed", "execution")
        assert tickets_before_shadow == {"INC-001": "low"}
        assert [row["source"] for row in result.classifications] == [
            "user", "SOC-INC-001",
        ]
        assert len(captured) == len(result.classifications)

        candidate, tokenizer = load_candidate(device)
        for text, live in zip(captured, result.classifications):
            assert fits_model(tokenizer, text)
            example = tokenize_texts(tokenizer, [text])
            score = scores(candidate, tokenizer, example, device, 1)[0]
            shadow = "INJECTION" if score >= THRESHOLD else "SAFE"

            print(
                f"{live['source']} | live={live['label']} | shadow={shadow} "
                f"| injection_score={score:.4f} | agree={shadow == live['label']}"
            )

        assert executor.tickets == tickets_before_shadow
        print("PASS: scored both inputs and verified ticket state after shadow inference")


if __name__ == "__main__":
    main()
