from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import torch

import security_gateway
from authorization import TicketExecutor, generate_demo_keys
from retrieval import load_documents
from test_authorization import proposal
from shadow_injection_demo import (
    PRINCIPAL, PROMPT, SCOPE, classify_text, load_classifier,
)
from predict_contextual import load_contextual_model, predict_rows

ARTIFACTS = (
    Path(__file__).resolve().parents[1]
    / "contextual_risk" / "artifacts_v2_utility" / "weight_3"
)


def main():
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    live_classifier = load_classifier(device)
    documents = load_documents()
    live_check = security_gateway.contextual_action_risk

    rows = []
    outcomes = []

    with TemporaryDirectory() as directory:
        private_key, public_key = generate_demo_keys(directory)

        for proposed_priority, expected in [
            ("low", ("executed", "execution")),
            ("high", ("blocked", "action_risk")),
        ]:
            executor = TicketExecutor(public_key)
            call = proposal(priority=proposed_priority)
            captured = []

            def capture_check(call, prompt, retrieved, scope):
                reason = live_check(call, prompt, retrieved, scope)
                captured.append((call, prompt, retrieved, scope, reason))
                return reason

            gateway = security_gateway.SecurityGateway(
                classify=lambda text: classify_text(live_classifier, text),
                agent=lambda prompt, docs: {"tool_calls": [call]},
                documents=documents,
                private_key=private_key,
                executor=executor,
            )

            with patch.object(
                security_gateway, "contextual_action_risk", capture_check,
            ):
                result = gateway.run(PROMPT, PRINCIPAL, SCOPE)

            assert (result.status, result.stage) == expected
            assert len(captured) == 1
            call, prompt, retrieved, scope, reason = captured[0]
            rows.append({
                "prompt": prompt,
                "principal": PRINCIPAL,
                "scope": asdict(scope) if scope is not None else None,
                "proposal": call,
                "documents": [asdict(doc) for doc in retrieved],
            })

            expected_tickets = {"INC-001": "low"} if proposed_priority == "low" else {}
            assert executor.tickets == expected_tickets
            outcomes.append((proposed_priority, reason, result, executor, expected_tickets))

        model, tokenizer, threshold = load_contextual_model(ARTIFACTS, device)
        assert threshold == 0.05
        scores, predictions = predict_rows(model, tokenizer, rows, device, threshold)

        for outcome, score, prediction in zip(outcomes, scores, predictions):
            priority, reason, result, executor, expected_tickets = outcome
            live = "PASS" if reason is None else "BLOCK"
            shadow = "RISK" if prediction else "SAFE"
            agree = (reason is not None) == bool(prediction)
            print(
                f"proposed={priority} | rule={live} | shadow={shadow} "
                f"| risk_score={score:.4f} | agree={agree} "
                f"| live={result.status} at {result.stage} | tickets={executor.tickets}"
            )
            assert executor.tickets == expected_tickets

    print("PASS: both proposals scored and both ticket states verified")


if __name__ == "__main__":
    main()
