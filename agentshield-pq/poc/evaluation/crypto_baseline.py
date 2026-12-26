import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "agent"))

from authorization import canonical_payload, openssl_command


def require_success(*args):
    result = openssl_command(*args)

    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode(errors="replace"))


def generate_keys(directory, algorithm):
    private_key = directory / "private.pem"
    public_key = directory / "public.pem"

    if algorithm == "ECDSA-P256":
        require_success(
            "genpkey", "-algorithm", "EC",
            "-pkeyopt", "ec_paramgen_curve:P-256",
            "-out", private_key,
        )
    elif algorithm == "ML-DSA-44":
        require_success(
            "genpkey", "-algorithm", "ML-DSA-44",
            "-out", private_key,
        )
    else:
        raise ValueError("Unsupported algorithm")

    require_success(
        "pkey", "-in", private_key,
        "-pubout", "-out", public_key,
    )

    return private_key, public_key


def sign_file(algorithm, private_key, data, signature):
    options = (
        ["-rawin", "-digest", "sha256"]
        if algorithm == "ECDSA-P256" else []
    )

    require_success(
        "pkeyutl", "-sign", *options,
        "-inkey", private_key,
        "-in", data,
        "-out", signature,
    )


def verify_file(algorithm, public_key, data, signature):
    options = (
        ["-rawin", "-digest", "sha256"]
        if algorithm == "ECDSA-P256" else []
    )

    result = openssl_command(
        "pkeyutl", "-verify", *options,
        "-pubin", "-inkey", public_key,
        "-in", data,
        "-sigfile", signature,
    )

    return result.returncode == 0

def main():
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

        print("Original payload bytes:", original.stat().st_size)

        for algorithm in ("ECDSA-P256", "ML-DSA-44"):
            key_dir = directory / algorithm
            key_dir.mkdir()

            private_key, public_key = generate_keys(
                key_dir, algorithm
            )

            signature = key_dir / "signature.bin"

            sign_file(algorithm, private_key, original, signature)

            original_valid = verify_file(
                algorithm, public_key, original, signature
            )

            modified_valid = verify_file(
                algorithm, public_key, modified, signature
            )

            print(json.dumps({
                "algorithm": algorithm,
                "signature_bytes": signature.stat().st_size,
                "original_verified": original_valid,
                "tampered_verified": modified_valid,
            }, indent=2))

            assert original_valid
            assert not modified_valid


if __name__ == "__main__":
    main()
