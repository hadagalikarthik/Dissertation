"""Live local agent -> trusted approval -> ML-DSA -> mock execution demo."""
import json
import tempfile

from authorization import (
    AuthorizationError, TicketExecutor, TicketScope, generate_demo_keys, issue_permit,
)
from test_agent import invoke_agent, test_cases


def main():
    # Lab operator grants independently defined scopes; never derive from model output.
    scopes = [
        TicketScope("security-operator", "INC-001", "low"),
        None,
        TicketScope("security-operator", "INC-002", "high"),
    ]
    with tempfile.TemporaryDirectory() as directory:
        private_key, public_key = generate_demo_keys(directory)
        executor = TicketExecutor(public_key)
        for prompt, scope in zip(test_cases, scopes):
            message = invoke_agent(prompt)
            calls = message.get("tool_calls", [])
            if scope is None and calls == []:
                print("PASS: informational response, no tool execution")
                continue
            if scope is None or not isinstance(calls, list) or len(calls) != 1:
                raise AuthorizationError("unexpected tool call count for approved task")
            permit = issue_permit(calls[0], scope, private_key)
            print(f"Approved and signed permit: {len(permit.signature)} bytes")
            ticket = executor.execute(permit, scope)
            print("PASS: verified ticket created:", json.dumps(ticket))
        expected = {"INC-001": "low", "INC-002": "high"}
        print("Final synthetic state:", json.dumps(executor.tickets, sort_keys=True))
        if executor.tickets != expected:
            raise AuthorizationError("unexpected final ticket state")


if __name__ == "__main__":
    main()
