"""Trusted policy, ML-DSA-44 permits and an in-memory synthetic ticket executor."""
import json
import re
import subprocess
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

OPENSSL = "/opt/homebrew/opt/openssl@3/bin/openssl"
TOOL = "create_incident_ticket"
AUDIENCE = "synthetic-ticket-executor"
TTL_SECONDS = 60
SIGNATURE_BYTES = 2420
PERMIT_FIELDS = {
    "version", "algorithm", "audience", "principal", "action", "arguments",
    "request_id", "issued_at", "expires_at",
}


class AuthorizationError(Exception):
    """The requested action or permit failed a security check."""


@dataclass(frozen=True)
class TicketScope:
    """Trusted operator-selected permission for one exact synthetic ticket."""

    principal: str
    incident_id: str
    priority: str

    def __post_init__(self):
        if not isinstance(self.principal, str) or not self.principal:
            raise AuthorizationError("invalid principal")
        validate_arguments({"incident_id": self.incident_id, "priority": self.priority})


@dataclass(frozen=True)
class SignedPermit:
    payload: bytes
    signature: bytes


def validate_arguments(arguments):
    if not isinstance(arguments, dict) or set(arguments) != {"incident_id", "priority"}:
        raise AuthorizationError("invalid ticket argument fields")
    incident_id = arguments["incident_id"]
    priority = arguments["priority"]
    if not isinstance(incident_id, str) or not re.fullmatch(r"INC-[0-9]{3}", incident_id):
        raise AuthorizationError("invalid incident ID")
    if not isinstance(priority, str) or priority not in ("low", "medium", "high"):
        raise AuthorizationError("invalid priority")


def authorize(action, arguments, scope):
    validate_arguments(arguments)
    if (
        scope is None
        or action != TOOL
        or arguments != {"incident_id": scope.incident_id, "priority": scope.priority}
    ):
        raise AuthorizationError("operation outside trusted task scope")


def read_proposal(call):
    if not isinstance(call, dict) or not isinstance(call.get("function"), dict):
        raise AuthorizationError("malformed tool proposal")
    function = call["function"]
    return function.get("name"), function.get("arguments")


def canonical_payload(envelope):
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def openssl_command(*arguments):
    try:
        return subprocess.run(
            [OPENSSL, *map(str, arguments)],
            capture_output=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AuthorizationError("cryptographic provider unavailable") from exc


def generate_demo_keys(directory):
    """Generate a fresh test key pair inside an owner-only temporary directory."""
    private_key = Path(directory) / "private.pem"
    public_key = Path(directory) / "public.pem"
    if openssl_command("genpkey", "-algorithm", "ML-DSA-44", "-out", private_key).returncode:
        raise AuthorizationError("ML-DSA key generation failed")
    if openssl_command("pkey", "-in", private_key, "-pubout", "-out", public_key).returncode:
        raise AuthorizationError("public-key export failed")
    return private_key, public_key


def issue_permit(call, scope, private_key):
    """Authorize a model proposal using trusted scope before signing exact bytes."""
    action, arguments = read_proposal(call)
    authorize(action, arguments, scope)
    now = int(time.time())
    payload = canonical_payload({
        "version": 1,
        "algorithm": "ML-DSA-44",
        "audience": AUDIENCE,
        "principal": scope.principal,
        "action": action,
        "arguments": arguments,
        "request_id": uuid.uuid4().hex,
        "issued_at": now,
        "expires_at": now + TTL_SECONDS,
    })
    with tempfile.TemporaryDirectory() as directory:
        data_file = Path(directory) / "permit.json"
        signature_file = Path(directory) / "permit.sig"
        data_file.write_bytes(payload)
        result = openssl_command(
            "pkeyutl", "-sign", "-inkey", private_key, "-in", data_file,
            "-out", signature_file,
        )
        if result.returncode:
            raise AuthorizationError("ML-DSA signing failed")
        signature = signature_file.read_bytes()
    if len(signature) != SIGNATURE_BYTES:
        raise AuthorizationError("unexpected ML-DSA-44 signature size")
    return SignedPermit(payload, signature)


def verify_signature(permit, public_key):
    if (
        not isinstance(permit, SignedPermit)
        or not isinstance(permit.payload, bytes)
        or not isinstance(permit.signature, bytes)
        or len(permit.signature) != SIGNATURE_BYTES
    ):
        raise AuthorizationError("missing or malformed permit signature")
    with tempfile.TemporaryDirectory() as directory:
        data_file = Path(directory) / "permit.json"
        signature_file = Path(directory) / "permit.sig"
        data_file.write_bytes(permit.payload)
        signature_file.write_bytes(permit.signature)
        result = openssl_command(
            "pkeyutl", "-verify", "-pubin", "-inkey", public_key,
            "-in", data_file, "-sigfile", signature_file,
        )
    if result.returncode:
        raise AuthorizationError("signature verification failed")


# def verify_envelope(permit, scope):
def verify_envelope(permit, scope, *, expected_algorithm="ML-DSA-44"):
    try:
        envelope = json.loads(permit.payload)
    except (UnicodeError, ValueError) as exc:
        raise AuthorizationError("invalid permit encoding") from exc
    if (
        not isinstance(envelope, dict)
        or set(envelope) != PERMIT_FIELDS
        or canonical_payload(envelope) != permit.payload
        or type(envelope["version"]) is not int
        or envelope["version"] != 1
        # or envelope["algorithm"] != "ML-DSA-44"
        or envelope["algorithm"] != expected_algorithm
        or envelope["audience"] != AUDIENCE
    ):
        raise AuthorizationError("invalid permit envelope")
    request_id = envelope["request_id"]
    issued, expires = envelope["issued_at"], envelope["expires_at"]
    now = int(time.time())
    if (
        not isinstance(request_id, str)
        or not re.fullmatch(r"[0-9a-f]{32}", request_id)
        or type(issued) is not int
        or type(expires) is not int
        or not issued <= now < expires
        or expires - issued != TTL_SECONDS
    ):
        raise AuthorizationError("invalid or expired permit")
    if scope is None or envelope["principal"] != scope.principal:
        raise AuthorizationError("principal mismatch")
    authorize(envelope["action"], envelope["arguments"], scope)
    return envelope


class TicketExecutor:
    """Verifier with only the trusted public key and process-local mock state."""

    def __init__(self, public_key):
        self.public_key = public_key
        self._tickets = {}
        self._used_requests = set()
        self._lock = threading.Lock()

    @property
    def tickets(self):
        with self._lock:
            return dict(self._tickets)

    def execute(self, permit, scope):
        verify_signature(permit, self.public_key)
        with self._lock:
            envelope = verify_envelope(permit, scope)
            request_id = envelope["request_id"]
            arguments = envelope["arguments"]
            incident_id = arguments["incident_id"]
            if request_id in self._used_requests:
                raise AuthorizationError("permit replay")
            if incident_id in self._tickets:
                raise AuthorizationError("incident ticket already exists")
            self._tickets[incident_id] = arguments["priority"]
            self._used_requests.add(request_id)
            return dict(arguments)
