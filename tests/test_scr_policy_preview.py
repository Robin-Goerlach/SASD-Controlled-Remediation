"""Local controller policy eligibility; never read actual policy or contact a host."""
import base64
from contextlib import ExitStack, redirect_stdout
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import apt_preflight, host_pin, inventory, maintenance_policy, playbook_catalog, remote, scr_preview

from sasd_admin import scr_result

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
EXPIRED = datetime(2026, 12, 11, tzinfo=timezone.utc)
KEY = base64.b64encode(host_pin.WIRE_PREFIX + b"x" * 32).decode("ascii")
CONSTRAINTS = {"mount": "/", "trigger_max_available_bytes": 100,
               "required_min_available_bytes": 200}


class PolicyPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "hosts.yml"
        self.path.write_bytes(inventory.serialize({
            "hosts": {"lab01": {"ansible_host": "192.0.2.10", "ansible_user": "ops"}},
            "children": {"sasd_targets": {"hosts": {"lab01": None}}},
        }, {}))
        self.catalog, _ = playbook_catalog.load(ROOT)
        row = playbook_catalog.exact(self.catalog, apt_preflight.ID)
        self.grant = {
            "host": "lab01", "address": "192.0.2.10", "ssh_user": "ops", "ssh_port": 22,
            "controller_uid": 1001, "ssh_host_ed25519": KEY, "playbook_id": apt_preflight.ID,
            "playbook_sha256": row["sha256"], "approval_ref": "LAB-PRIVATE-001",
            "not_before_utc": "2026-12-10T00:00:00Z", "expires_at_utc": "2026-12-11T00:00:00Z",
            "constraints": dict(CONSTRAINTS),
        }
        self.addCleanup(self.forbid().close)

    def forbid(self):
        stack = ExitStack()
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for module, name in ((remote, "run_process"), (remote, "ansible_probe"), (apt_preflight, "run")):
            stack.enter_context(patch.object(module, name, side_effect=AssertionError("Dispatch forbidden")))
        stack.enter_context(patch.object(maintenance_policy, "read_policy",
                                        side_effect=AssertionError("Real policy read forbidden")))
        return stack

    def raw(self, grants=None):
        return json.dumps({"schema_version": 2, "grants": [self.grant] if grants is None else grants}).encode()

    def request(self, **changes):
        return json.dumps({"schema_version": 1, "operation": apt_preflight.ID,
                           "target": "lab01", "parameters": dict(CONSTRAINTS), **changes}).encode()

    def verify_safe(self, result):
        self.assertEqual(scr_result.decode(json.dumps(result).encode(),
                                          expected_exit_code=result["exit_code"],
                                          expected_mode="local-policy-check"), result)
        self.assertEqual(result["execution_mode"], "local-policy-check")
        for key in ("host_key_verified", "target_contacted", "dispatch_attempted",
                    "changed", "execution_enabled", "approval_granted"):
            self.assertIs(result[key], False, key)
        self.assertEqual(result["target_readiness"], "not_checked")
        self.assertIsNone(result["verification_passed"])
        text = json.dumps(result)
        for private in (KEY, "LAB-PRIVATE-001", "192.0.2.10", "private-error", "_host_key",
                        "policy_sha256", "effective_constraints"):
            self.assertNotIn(private, text)
        return result

    def call(self, *, reads=None, raw=None, uid=1001, times=None):
        with patch.object(maintenance_policy, "read_policy",
                          side_effect=[self.raw(), self.raw()] if reads is None else reads) as reader, \
             patch.object(scr_preview, "controller_uid", return_value=uid), \
             patch.object(scr_preview, "utc_now", side_effect=[NOW, NOW] if times is None else times):
            result = scr_preview.preview(self.request() if raw is None else raw,
                                         source_root=ROOT, inventory_path=self.path, check_policy=True)
        return self.verify_safe(result), reader.call_count

    def test_exact_grant_revalidated_without_authorization(self):
        result, calls = self.call()
        self.assertEqual(calls, 2)
        self.assertEqual((result["status"], result["exit_code"]), ("planned", 0))
        for key in ("local_validation_passed", "policy_checked", "policy_valid",
                    "policy_matched", "request_constraints_match"):
            self.assertIs(result[key], True)

    def test_invalid_request_and_root_never_read_policy(self):
        for raw, uid in ((b"{}", 1001), (self.request(), None)):
            result, calls = self.call(raw=raw, uid=uid, reads=[])
            self.assertEqual(calls, 0)
            self.assertEqual(result["exit_code"], 3)
            self.assertIs(result["policy_checked"], False)
        with patch.object(scr_preview.os, "getuid", return_value=0), \
             patch.object(scr_preview.os, "geteuid", return_value=0):
            self.assertIsNone(scr_preview.controller_uid())
        with patch.object(scr_preview.os, "getuid", return_value=1001), \
             patch.object(scr_preview.os, "geteuid", return_value=1002):
            self.assertIsNone(scr_preview.controller_uid())

    def test_absent_wrong_or_expired_grant(self):
        cases = [([], NOW), ([{**self.grant, "controller_uid": 1002}], NOW),
                 ([{**self.grant, "ssh_user": "other"}], NOW),
                 ([{**self.grant, "address": "192.0.2.11"}], NOW),
                 ([{**self.grant, "ssh_port": 2222}], NOW), ([self.grant], EXPIRED)]
        for grants, now in cases:
            with self.subTest(grants=bool(grants), now=now):
                result, calls = self.call(reads=[self.raw(grants)], times=[now])
                self.assertEqual(calls, 1)
                self.assertEqual(result["exit_code"], 3)
                self.assertIs(result["policy_matched"], False)
                self.assertIsNone(result["request_constraints_match"])

    def test_parameters_require_exact_grant(self):
        for field, value in (("trigger_max_available_bytes", 50),
                             ("trigger_max_available_bytes", 150),
                             ("required_min_available_bytes", 150),
                             ("required_min_available_bytes", 300)):
            result, calls = self.call(raw=self.request(parameters={**CONSTRAINTS, field: value}))
            self.assertEqual(calls, 1)
            self.assertEqual(result["reason"], "request_constraints_mismatch")
            self.assertIs(result["policy_matched"], True)
            self.assertIs(result["request_constraints_match"], False)
            self.assertEqual(result["exit_code"], 3)

    def test_bad_policy_is_not_authorization(self):
        for data in (b"{}", b'{"schema_version":2,"grants":[],"grants":[]}',
                     self.raw([{**self.grant, "playbook_sha256": "0"*64}]),
                     self.raw([{**self.grant, "ssh_host_ed25519": "invalid"}]),
                     self.raw([self.grant, self.grant])):
            result, calls = self.call(reads=[data])
            self.assertEqual(calls, 1)
            self.assertEqual(result["reason"], "controller_policy_rejected")
            self.assertIs(result["policy_checked"], False)
        result, calls = self.call(reads=[FileNotFoundError("private-error")])
        self.assertEqual(result["exit_code"], 5)
        self.assertEqual(result["reason"], "controller_policy_unavailable")

    def test_revocation_or_expiry_during_revalidation(self):
        for reads, times in (([self.raw(), self.raw([])], [NOW, NOW]),
                             ([self.raw(), self.raw()], [NOW, EXPIRED]),
                             ([self.raw(), OSError("private-error")], [NOW, NOW]),
                             ([self.raw(), RecursionError("private-error")], [NOW, NOW])):
            result, calls = self.call(reads=reads, times=times)
            self.assertEqual(calls, 2)
            self.assertEqual(result["reason"], "local_context_changed")
            self.assertEqual(result["exit_code"], 3)
            self.assertIs(result["policy_matched"], False)
            self.assertIsNone(result["request_constraints_match"])

    def test_inventory_change_during_policy_read(self):
        original = self.path.read_bytes()
        def change():
            self.path.write_bytes(original.replace(b"192.0.2.10", b"192.0.2.11"))
            return self.raw()
        with patch.object(maintenance_policy, "read_policy", side_effect=change), \
             patch.object(scr_preview, "controller_uid", return_value=1001), \
             patch.object(scr_preview, "utc_now", return_value=NOW):
            result = self.verify_safe(scr_preview.preview(self.request(), source_root=ROOT,
                                                          inventory_path=self.path, check_policy=True))
        self.assertEqual(result["reason"], "local_context_changed")
        self.assertEqual(result["exit_code"], 3)

    def test_cli_explicit_policy_mode(self):
        with patch.object(maintenance_policy, "read_policy", return_value=self.raw()), \
             patch.object(scr_preview, "controller_uid", return_value=1001), \
             patch.object(scr_preview, "utc_now", return_value=NOW), \
             patch.object(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(self.request()))), \
             redirect_stdout(io.StringIO()) as out:
            rc = scr_preview.main(["--source-root", str(ROOT), "--inventory", str(self.path), "--check-policy"])
        self.assertEqual(rc, 0)
        self.assertIs(self.verify_safe(json.loads(out.getvalue()))["policy_matched"], True)


if __name__ == "__main__":
    unittest.main()
