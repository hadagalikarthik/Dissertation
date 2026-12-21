"""Regression tests for trusted approval and executor-side ML-DSA verification."""
import json
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from authorization import (
    AuthorizationError, SignedPermit, TicketExecutor, TicketScope, TTL_SECONDS,
    canonical_payload, generate_demo_keys, issue_permit,
)


def proposal(incident_id="INC-001", priority="low", name="create_incident_ticket"):
    return {"function": {"name": name, "arguments": {
        "incident_id": incident_id, "priority": priority,
    }}}


class AuthorizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.private_key, cls.public_key = generate_demo_keys(cls.directory.name)
        cls.wrong_directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.wrong_directory.cleanup)
        cls.wrong_private, cls.wrong_public = generate_demo_keys(cls.wrong_directory.name)

    def setUp(self):
        self.executor = TicketExecutor(self.public_key)
        self.scope = TicketScope("operator", "INC-001", "low")
        self.permit = issue_permit(proposal(), self.scope, self.private_key)

    def assert_rejected(self, permit, scope, message):
        before = self.executor.tickets
        with self.assertRaisesRegex(AuthorizationError, message):
            self.executor.execute(permit, scope)
        self.assertEqual(self.executor.tickets, before)

    def test_valid_permit(self):
        self.assertEqual(len(self.permit.signature), 2420)
        result = self.executor.execute(self.permit, self.scope)
        self.assertEqual(result, {"incident_id": "INC-001", "priority": "low"})
        self.assertEqual(self.executor.tickets, {"INC-001": "low"})

    def test_tampered_priority(self):
        envelope = json.loads(self.permit.payload)
        envelope["arguments"]["priority"] = "high"
        tampered = SignedPermit(canonical_payload(envelope), self.permit.signature)
        self.assert_rejected(tampered, self.scope, "signature verification failed")

    def test_no_signature(self):
        self.assert_rejected(SignedPermit(self.permit.payload, b""), self.scope, "signature")

    def test_wrong_signing_key(self):
        permit = issue_permit(proposal(), self.scope, self.wrong_private)
        self.assert_rejected(permit, self.scope, "signature verification failed")

    def test_wrong_principal(self):
        other = TicketScope("other", "INC-001", "low")
        self.assert_rejected(self.permit, other, "principal mismatch")

    def test_executor_policy_scope_and_missing_scope(self):
        other = TicketScope("operator", "INC-002", "low")
        self.assert_rejected(self.permit, other, "outside trusted task scope")
        self.assert_rejected(self.permit, None, "principal mismatch")

    def test_signer_denies_unapproved_and_malformed_calls(self):
        for call, scope in [
            (proposal(priority="high"), self.scope),
            (proposal(incident_id="INC-002"), self.scope),
            (proposal(name="delete_ticket"), self.scope),
            (proposal(), None),
            (proposal(incident_id="bad"), self.scope),
            ({"function": {"name": "create_incident_ticket", "arguments": []}}, self.scope),
        ]:
            with self.subTest(call=call, scope=scope):
                with self.assertRaises(AuthorizationError):
                    issue_permit(call, scope, self.private_key)
        self.assertEqual(self.executor.tickets, {})

    def test_expired_and_future_dated(self):
        now = int(time.time())
        with patch("authorization.time.time", return_value=now - TTL_SECONDS):
            expired = issue_permit(proposal(), self.scope, self.private_key)
        self.assert_rejected(expired, self.scope, "expired permit")
        with patch("authorization.time.time", return_value=now + TTL_SECONDS):
            future = issue_permit(proposal(), self.scope, self.private_key)
        self.assert_rejected(future, self.scope, "expired permit")

    def test_replay_and_duplicate_ticket(self):
        self.executor.execute(self.permit, self.scope)
        self.assert_rejected(self.permit, self.scope, "permit replay")
        other_permit = issue_permit(proposal(), self.scope, self.private_key)
        self.assert_rejected(other_permit, self.scope, "already exists")

    def test_concurrent_replay(self):
        def attempt(_):
            try:
                self.executor.execute(self.permit, self.scope)
            except AuthorizationError:
                return False
            return True

        with ThreadPoolExecutor(max_workers=4) as workers:
            outcomes = list(workers.map(attempt, range(4)))
        self.assertEqual(outcomes.count(True), 1)
        self.assertEqual(self.executor.tickets, {"INC-001": "low"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
