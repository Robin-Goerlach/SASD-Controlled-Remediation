"""Internal M3.5 lab context, synthetic fixtures only; no native checks."""
import configparser
from contextlib import ExitStack
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import (apt_workflow, apt_preflight, apt_privileged, apt_postcheck,
                        host_pin, inventory, maintenance_policy, playbook_catalog,
                        remote, scr_lab_context, scr_preview)
import base64

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
KEY = base64.b64encode(host_pin.WIRE_PREFIX + b"x" * 32).decode("ascii")


class LabContextTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for mod, name in ((apt_workflow, "check"), (apt_preflight, "run"),
                          (apt_privileged, "run"), (apt_postcheck, "run"),
                          (remote, "ansible_probe"), (remote, "run_process")):
            stack.enter_context(patch.object(mod, name, side_effect=AssertionError("Dispatch forbidden")))
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "hosts.yml"
        self.path.write_bytes(inventory.serialize({
            "hosts": {"lab01": {"ansible_host": "192.0.2.10", "ansible_user": "ops"}},
            "children": {"sasd_targets": {"hosts": {"lab01": None}}},
        }, {}))
        self.constraints = {"mount": "/", "trigger_max_available_bytes": 100,
                            "required_min_available_bytes": 200}
        self.raw = json.dumps({"schema_version": 1, "operation": apt_preflight.ID,
                               "target": "lab01", "parameters": self.constraints}).encode()
        catalog, _ = playbook_catalog.load(ROOT)
        self.grant = {"host": "lab01", "address": "192.0.2.10", "ssh_user": "ops",
                      "ssh_port": 22, "controller_uid": 1001, "playbook_id": apt_preflight.ID,
                      "playbook_sha256": playbook_catalog.exact(catalog, apt_preflight.ID)["sha256"],
                      "approval_ref": "LAB-FIXTURE", "not_before_utc": "2026-12-10T00:00:00Z",
                      "expires_at_utc": "2026-12-11T00:00:00Z", "constraints": self.constraints,
                      "ssh_host_ed25519": KEY}
        self.reader = stack.enter_context(patch.object(maintenance_policy, "read_policy",
                                     side_effect=lambda: self.policy()))
        self.uid = stack.enter_context(patch.object(scr_preview, "controller_uid", return_value=1001))
        self.clock = stack.enter_context(patch.object(scr_preview, "utc_now", return_value=NOW))

    def policy(self):
        return json.dumps({"schema_version": 2, "grants": [self.grant]}).encode()

    def prepare(self, **overrides):
        args = {"raw": self.raw, "source_root": ROOT, "inventory_path": self.path,
                "confirmed_target": "lab01", "confirm_check_only": True, "timeout": 30}
        return scr_lab_context.prepare(**{**args, **overrides})

    def test_exact_context_and_revalidation_without_dispatch(self):
        snap = self.prepare()
        self.assertEqual(self.reader.call_count, 2)
        self.assertEqual(snap.timeout, 30)
        self.assertNotIn(KEY, repr(snap))
        self.assertNotIn("LAB-FIXTURE", repr(snap))
        snap.revalidate()
        self.assertEqual(self.reader.call_count, 3)

    def test_missing_confirmation_or_invalid_input_never_reads_policy(self):
        for case in ({"confirmed_target": "other"}, {"confirm_check_only": False},
                     {"confirm_check_only": 1}, {"timeout": True}, {"timeout": 0},
                     {"timeout": 121}, {"raw": b"{}"}, {"source_root": "."}):
            with self.subTest(case=case), self.assertRaises(scr_lab_context.LabContextError):
                self.prepare(**case)
        self.reader.assert_not_called()

    def test_root_or_mismatched_policy_rejected(self):
        self.uid.return_value = None
        with self.assertRaises(scr_lab_context.LabContextError):
            self.prepare()
        self.reader.assert_not_called()
        self.uid.return_value = 1001
        self.grant["constraints"] = {**self.constraints, "required_min_available_bytes": 300}
        with self.assertRaises(scr_lab_context.LabContextError):
            self.prepare()

    def test_expiry_and_inventory_changes_invalidate_snapshot(self):
        snap = self.prepare()
        self.clock.return_value = datetime(2026, 12, 11, tzinfo=timezone.utc)
        with self.assertRaises(inventory.InventoryError):
            snap.revalidate()
        self.clock.return_value = NOW
        self.path.write_bytes(self.path.read_bytes().replace(b"192.0.2.10", b"192.0.2.11"))
        with self.assertRaises(inventory.InventoryError):
            snap.revalidate()

    def test_changed_grant_or_uid_invalidate_snapshot(self):
        snap = self.prepare()
        self.grant["approval_ref"] = "CHANGED"
        with self.assertRaises(inventory.InventoryError):
            snap.revalidate()
        self.grant["approval_ref"] = "LAB-FIXTURE"
        self.uid.return_value = 1002
        with self.assertRaises(inventory.InventoryError):
            snap.revalidate()

    def test_transport_configuration_error_stops_before_revalidation(self):
        with patch("sasd_admin.scr_transport_preview.prepare",
                   side_effect=configparser.Error("private-path")), \
             self.assertRaises(scr_lab_context.LabContextError) as exc:
            self.prepare()
        self.assertEqual(str(exc.exception), "lab_context_rejected")
        self.assertEqual(self.reader.call_count, 1)

    def test_failure_after_transport_preparation_is_redacted(self):
        self.reader.side_effect = [self.policy(), RecursionError("private-message")]
        with self.assertRaises(scr_lab_context.LabContextError) as exc:
            self.prepare()
        self.assertEqual(str(exc.exception), "lab_context_rejected")


if __name__ == "__main__":
    unittest.main()
