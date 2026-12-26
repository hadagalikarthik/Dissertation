import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from crypto_execution import (
    issue_benchmark_permit,
    BenchmarkExecutor,
    generate_keys,
    TicketScope,
)

from evaluation_metrics import latency_metrics

ALGORITHMS = ("UNSIGNED", "ECDSA-P256", "ML-DSA-44")
WARMUP = 5
REPETITIONS = 100
def main():
    scope = TicketScope("security-operator", "INC-001", "low")

    call = {
        "function": {
            "name": "create_incident_ticket",
            "arguments": {
                "incident_id": "INC-001",
                "priority": "low",
            },
        }
    }

    records = []

    with TemporaryDirectory() as directory:
        directory = Path(directory)

        keys = {"UNSIGNED": (None, None)}

        for algorithm in ALGORITHMS[1:]:
            key_dir = directory / algorithm
            key_dir.mkdir()
            keys[algorithm] = generate_keys(key_dir, algorithm)

        for iteration in range(WARMUP + REPETITIONS):
            shift = iteration % len(ALGORITHMS)
            order = ALGORITHMS[shift:] + ALGORITHMS[:shift]

            for algorithm in order:
                private_key, public_key = keys[algorithm]

                # Fresh isolated execution state for every request.
                executor = BenchmarkExecutor(
                    algorithm, public_key
                )

                start = perf_counter()

                permit = issue_benchmark_permit(
                    call, scope, algorithm, private_key
                )

                issued = perf_counter()

                executor.execute(permit, scope)

                finished = perf_counter()

                assert executor.tickets == {"INC-001": "low"}

                if iteration >= WARMUP:
                    records.append({
                        "algorithm": algorithm,
                        "iteration": iteration - WARMUP + 1,
                        "issuance_ms": (issued - start) * 1000,
                        "execution_ms": (finished - issued) * 1000,
                        "end_to_end_ms": (finished - start) * 1000,
                        "payload_bytes": len(permit.payload),
                        "signature_bytes": len(permit.signature),
                        "raw_request_bytes": (
                            len(permit.payload) + len(permit.signature)
                        ),
                    })
    results = {}

    for algorithm in ALGORITHMS:
        rows = [
            row for row in records
            if row["algorithm"] == algorithm
        ]

        assert len(rows) == REPETITIONS

        end_to_end = latency_metrics(
            [row["end_to_end_ms"] for row in rows]
        )

        results[algorithm] = {
            "successful_executions": len(rows),
            "issuance": latency_metrics(
                [row["issuance_ms"] for row in rows]
            ),
            "execution": latency_metrics(
                [row["execution_ms"] for row in rows]
            ),
            "end_to_end": end_to_end,
            "payload_bytes_max": max(
                row["payload_bytes"] for row in rows
            ),
            "signature_bytes_max": max(
                row["signature_bytes"] for row in rows
            ),
            "raw_request_bytes_max": max(
                row["raw_request_bytes"] for row in rows
            ),
            "sequential_operations_per_second": (
                1000 / end_to_end["mean_ms"]
            ),
        }

    output = (
        Path(__file__).resolve().parent
        / "results" / "crypto_execution"
    )
    output.mkdir(parents=True, exist_ok=True)

    (output / "metrics.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )

    (output / "measurements.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in records)
    )

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
