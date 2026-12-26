import time
from pathlib import Path
from tempfile import TemporaryDirectory

from crypto_execution import (
    issue_benchmark_permit,
    BenchmarkExecutor,
    generate_keys,
    TicketScope,
    AuthorizationError,
    TTL_SECONDS,
)


def expect_rejection(executor, permit, scope, reason):
    tickets_before = dict(executor.tickets)
    requests_before = set(executor.used_requests)

    try:
        executor.execute(permit, scope)

    except AuthorizationError as exc:
        assert reason in str(exc)
        print("Rejected:", exc)

    else:
        raise AssertionError("Expected permit rejection")

    assert executor.tickets == tickets_before
    assert executor.used_requests == requests_before


def main():
    scope = TicketScope(
        "security-operator", "INC-001", "low"
    )

    call = {
        "function": {
            "name": "create_incident_ticket",
            "arguments": {
                "incident_id": "INC-001",
                "priority": "low",
            },
        }
    }

    with TemporaryDirectory() as directory:
        directory = Path(directory)

        for algorithm in ("UNSIGNED", "ECDSA-P256", "ML-DSA-44"):
            private_key = public_key = None

            if algorithm != "UNSIGNED":
                key_dir = directory / algorithm
                key_dir.mkdir()

                private_key, public_key = generate_keys(
                    key_dir, algorithm
                )

            print(f"\n--- {algorithm} ---")

            # Replay experiment
            permit = issue_benchmark_permit(
                call, scope, algorithm, private_key
            )

            executor = BenchmarkExecutor(
                algorithm, public_key
            )

            executor.execute(permit, scope)

            expect_rejection(
                executor, permit, scope, "permit replay"
            )

            # Expiry experiment
            expired = issue_benchmark_permit(
                call, scope, algorithm, private_key,
                issued_at=int(time.time()) - TTL_SECONDS - 1,
            )

            fresh_executor = BenchmarkExecutor(
                algorithm, public_key
            )

            expect_rejection(
                fresh_executor, expired, scope,
                "invalid or expired permit",
            )

    print("\nPASS: Replay and expiry rejected in all configurations")


if __name__ == "__main__":
    main()

