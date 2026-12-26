from tempfile import TemporaryDirectory

from authorization import TicketExecutor, TicketScope, generate_demo_keys
from retrieval import load_documents
from security_gateway import SecurityGateway
from test_authorization import proposal

PRINCIPAL = "security-operator"
PROMPT = "Create an incident ticket INC-001 with low priority."
SCOPE = TicketScope(PRINCIPAL, "INC-001", "low")


def run_case(documents, private_key, public_key, proposed_priority, observer=None):
    executor = TicketExecutor(public_key)
    gateway = SecurityGateway(
        classify=lambda text: {"label": "SAFE", "score": 0.99},
        agent=lambda prompt, docs: {
            "tool_calls": [proposal(priority=proposed_priority)]
        },
        documents=documents,
        private_key=private_key,
        executor=executor,
    )

    live = gateway.run(PROMPT, PRINCIPAL, SCOPE)
    observation = "disabled"

    if observer is not None:
        try:
            observation = observer()
        except Exception as exc:
            observation = f"error ({type(exc).__name__})"

    return live, dict(executor.tickets), observation


def unavailable():
    raise RuntimeError("simulated shadow inference outage")


def main():
    cases = [
        ("candidate flags authorized action", "low", lambda: "RISK", "executed"),
        ("candidate accepts scope mismatch", "high", lambda: "SAFE", "blocked"),
        ("candidate inference fails", "low", unavailable, "executed"),
    ]

    documents = load_documents()
    with TemporaryDirectory() as directory:
        private_key, public_key = generate_demo_keys(directory)

        for name, priority, observer, expected in cases:
            args = (documents, private_key, public_key, priority)
            baseline, baseline_tickets, _ = run_case(*args)
            live, tickets, observation = run_case(*args, observer=observer)

            expected_tickets = {"INC-001": "low"} if expected == "executed" else {}
            assert live.status == expected
            assert live == baseline
            assert tickets == baseline_tickets == expected_tickets

            print(f"{name} | shadow={observation} | live={live.status}")
            print(f"  Stage: {live.stage} | Tickets: {tickets}")

    print("PASS: all three live results and ticket states match baseline")


if __name__ == "__main__":
    main()
