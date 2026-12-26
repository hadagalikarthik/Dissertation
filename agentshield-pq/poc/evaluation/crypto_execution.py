import json
import time
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory

from crypto_baseline import (
    generate_keys, sign_file, verify_file,
    canonical_payload,
)

from authorization import (
    AUDIENCE, TTL_SECONDS,
    AuthorizationError, SignedPermit, TicketScope,
    read_proposal, authorize, verify_envelope,
)


# def issue_benchmark_permit(call, scope, algorithm, private_key):
def issue_benchmark_permit(
    call, scope, algorithm, private_key, *, issued_at=None
):
    action, arguments = read_proposal(call)

    # Same issuer-side authorization for all configurations.
    authorize(action, arguments, scope)

    # now = int(time.time())
    now = int(time.time()) if issued_at is None else issued_at

    payload = canonical_payload({
        "version": 1,
        "algorithm": algorithm,
        "audience": AUDIENCE,
        "principal": scope.principal,
        "action": action,
        "arguments": arguments,
        "request_id": uuid.uuid4().hex,
        "issued_at": now,
        "expires_at": now + TTL_SECONDS,
    })

    if algorithm == "UNSIGNED":
        return SignedPermit(payload, b"")

    with TemporaryDirectory() as directory:
        data = Path(directory) / "permit.json"
        signature = Path(directory) / "permit.sig"

        data.write_bytes(payload)

        sign_file(algorithm, private_key, data, signature)

        return SignedPermit(payload, signature.read_bytes())

class BenchmarkExecutor:
    def __init__(self, algorithm, public_key):
        self.algorithm = algorithm
        self.public_key = public_key
        self.tickets = {}
        self.used_requests = set()

    def execute(self, permit, scope):
        if self.algorithm != "UNSIGNED":
            with TemporaryDirectory() as directory:
                data = Path(directory) / "permit.json"
                signature = Path(directory) / "permit.sig"

                data.write_bytes(permit.payload)
                signature.write_bytes(permit.signature)

                if not verify_file(
                    self.algorithm, self.public_key,
                    data, signature,
                ):
                    raise AuthorizationError("signature verification failed")

        envelope = verify_envelope(
            permit, scope,
            expected_algorithm=self.algorithm,
        )

        request_id = envelope["request_id"]
        arguments = envelope["arguments"]
        incident = arguments["incident_id"]

        if request_id in self.used_requests:
            raise AuthorizationError("permit replay")

        if incident in self.tickets:
            raise AuthorizationError("duplicate incident")

        self.tickets[incident] = arguments["priority"]
        self.used_requests.add(request_id)

        return dict(arguments)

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

            permit = issue_benchmark_permit(
                call, scope, algorithm, private_key
            )

            executor = BenchmarkExecutor(algorithm, public_key)
            executor.execute(permit, scope)

            print(f"\n{algorithm}")
            print("Original tickets:", executor.tickets)

            modified = json.loads(permit.payload)
            modified["arguments"]["priority"] = "high"

            tampered = SignedPermit(
                canonical_payload(modified),
                permit.signature,
            )

            fresh_executor = BenchmarkExecutor(algorithm, public_key)

            try:
                fresh_executor.execute(tampered, scope)
            except AuthorizationError as exc:
                print("Tampered permit rejected:", exc)

            assert fresh_executor.tickets == {}


if __name__ == "__main__":
    main()
