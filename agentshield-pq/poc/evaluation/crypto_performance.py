import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from crypto_baseline import (
    generate_keys, sign_file, verify_file,
    canonical_payload, openssl_command,
)

from evaluation_metrics import latency_metrics

WARMUP = 5
REPETITIONS = 100
ALGORITHMS = ("ECDSA-P256", "ML-DSA-44")


def timed(function, *args):
    start = perf_counter()
    result = function(*args)
    elapsed_ms = (perf_counter() - start) * 1000
    return result, elapsed_ms

def main():
    records = []
    key_generation = {}

    with TemporaryDirectory() as directory:
        directory = Path(directory)

        original = directory / "original.json"
        modified = directory / "modified.json"

        action = {
            "action": "create_incident_ticket",
            "incident_id": "INC-001",
            "priority": "low",
        }

        original.write_bytes(canonical_payload(action))
        modified.write_bytes(
            canonical_payload({**action, "priority": "high"})
        )

        payload_bytes = original.stat().st_size
        keys = {}

        for algorithm in ALGORITHMS:
            key_dir = directory / algorithm
            key_dir.mkdir()

            keys[algorithm], elapsed = timed(
                generate_keys, key_dir, algorithm
            )

            key_generation[algorithm] = elapsed

        for iteration in range(WARMUP + REPETITIONS):
            # Alternate algorithm order.
            order = (
                ALGORITHMS if iteration % 2 == 0
                else ALGORITHMS[::-1]
            )

            for algorithm in order:
                private_key, public_key = keys[algorithm]
                signature = directory / algorithm / "signature.bin"

                _, sign_ms = timed(
                    sign_file, algorithm, private_key,
                    original, signature,
                )

                valid, verify_ms = timed(
                    verify_file, algorithm, public_key,
                    original, signature,
                )

                tampered_valid, tamper_ms = timed(
                    verify_file, algorithm, public_key,
                    modified, signature,
                )

                assert valid
                assert not tampered_valid

                if iteration >= WARMUP:
                    records.append({
                        "algorithm": algorithm,
                        "iteration": iteration - WARMUP + 1,
                        "sign_ms": sign_ms,
                        "verify_ms": verify_ms,
                        "tamper_verify_ms": tamper_ms,
                        "signature_bytes": signature.stat().st_size,
                        "original_verified": valid,
                        "tampered_verified": tampered_valid,
                    })
    results = {
        "openssl_version": openssl_command(
            "version"
        ).stdout.decode().strip(),
        "payload_bytes": payload_bytes,
        "warmup_per_algorithm": WARMUP,
        "repetitions_per_algorithm": REPETITIONS,
        "key_generation_ms": key_generation,
        "algorithms": {},
    }

    for algorithm in ALGORITHMS:
        rows = [
            row for row in records
            if row["algorithm"] == algorithm
        ]

        sizes = [row["signature_bytes"] for row in rows]

        results["algorithms"][algorithm] = {
            "signing": latency_metrics(
                [row["sign_ms"] for row in rows]
            ),
            "verification": latency_metrics(
                [row["verify_ms"] for row in rows]
            ),
            "tampered_verification": latency_metrics(
                [row["tamper_verify_ms"] for row in rows]
            ),
            "signature_bytes_min": min(sizes),
            "signature_bytes_max": max(sizes),
            "raw_message_bytes_max": payload_bytes + max(sizes),
            "tamper_rejections": sum(
                not row["tampered_verified"] for row in rows
            ),
        }

    output = Path(__file__).resolve().parent / "results" / "crypto"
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
