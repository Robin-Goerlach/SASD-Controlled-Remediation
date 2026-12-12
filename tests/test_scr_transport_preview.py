"""Pinned transport preview tests; no SSH, Ansible or target access."""
import base64
from contextlib import ExitStack
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import (apt_preflight, host_pin, inventory, maintenance_policy,
                        playbook_catalog, remote, scr_preview, scr_transport_preview)

from sasd_admin import scr_result

ROOT = Path(__file__).resolve().parents[1]
KEY = base64.b64encode(host_pin.WIRE_PREFIX + b"x"*32).decode("ascii")
KEY2 = base64.b64encode(host_pin.WIRE_PREFIX + b"y"*32).decode("ascii")
NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
TARGET = {"name": "lab01", "address": "192.0.2.10", "user": "ops", "port": 2222}
CONSTRAINTS = {"mount": "/", "trigger_max_available_bytes": 100, "required_min_available_bytes": 200}


class TransportPreviewTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for name in ("run_process", "ansible_probe", "executable"):
            stack.enter_context(patch.object(remote, name, side_effect=AssertionError("Dispatch forbidden")))
        stack.enter_context(patch.object(maintenance_policy, "read_policy",
                                        side_effect=AssertionError("Real policy forbidden")))
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "hosts.yml"
        self.path.write_bytes(inventory.serialize({
            "hosts": {"lab01": {"ansible_host": TARGET["address"],
                                "ansible_user": TARGET["user"], "ansible_port": TARGET["port"]}},
            "children": {"sasd_targets": {"hosts": {"lab01": None}}},
        }, {}))
        self.catalog, _ = playbook_catalog.load(ROOT)
        row = playbook_catalog.exact(self.catalog, apt_preflight.ID)
        self.grant = {
            "host": "lab01", "address": TARGET["address"], "ssh_user": TARGET["user"],
            "ssh_port": TARGET["port"], "controller_uid": 1001, "ssh_host_ed25519": KEY,
            "playbook_id": apt_preflight.ID, "playbook_sha256": row["sha256"],
            "approval_ref": "SYNTHETIC-TRANSPORT", "not_before_utc": "2026-12-10T00:00:00Z",
            "expires_at_utc": "2026-12-11T00:00:00Z", "constraints": CONSTRAINTS,
        }
        self.raw = json.dumps({"schema_version": 1, "operation": apt_preflight.ID,
                               "target": "lab01", "parameters": CONSTRAINTS}).encode()

    def policy(self, key=KEY, grants=True):
        return json.dumps({"schema_version": 2, "grants":
                           [{**self.grant, "ssh_host_ed25519": key}] if grants else []}).encode()

    def call(self, reads):
        with patch.object(maintenance_policy, "read_policy", side_effect=reads), \
             patch.object(scr_preview, "controller_uid", return_value=1001), \
             patch.object(scr_preview, "utc_now", return_value=NOW):
            result = scr_preview.preview(self.raw, source_root=ROOT, inventory_path=self.path,
                                         check_policy=True, prepare_transport=True)
        self.assertEqual(scr_result.decode(json.dumps(result).encode(),
                                          expected_exit_code=result["exit_code"],
                                          expected_mode="local-transport-preview"), result)
        for field in ("host_key_verified", "target_contacted", "dispatch_attempted",
                      "changed", "execution_enabled", "approval_granted"):
            self.assertIs(result[field], False)
        self.assertIsNone(result["verification_passed"])
        self.assertEqual(result["target_readiness"], "not_checked")
        self.assertEqual(result["execution_mode"], "local-transport-preview")
        for value in (KEY, KEY2, TARGET["address"], "SYNTHETIC-TRANSPORT", "maintenance_known_hosts"):
            self.assertNotIn(value, json.dumps(result))
        return result

    def test_exact_pinned_transport_is_discarded(self):
        original = remote.prepare_ansible
        folders = []
        def capture(folder, target, *, host_key):
            folders.append(folder)
            self.assertEqual(target, TARGET)
            self.assertEqual(host_key, KEY)
            return original(folder, target, host_key=host_key)
        with patch.object(remote, "prepare_ansible", side_effect=capture):
            result = self.call([self.policy(), self.policy()])
        self.assertEqual(result["exit_code"], 0)
        self.assertIs(result["transport_prepared"], True)
        self.assertEqual(result["reason"], "local_transport_preparation_only")
        self.assertEqual(len(folders), 1)
        self.assertFalse(folders[0].exists())

    def test_no_policy_no_preparation(self):
        with patch.object(remote, "prepare_ansible", side_effect=AssertionError("Must not prepare")):
            result = self.call([self.policy(grants=False)])
            self.assertEqual(result["exit_code"], 3)
            self.assertIsNone(result["transport_prepared"])
            result = scr_preview.preview(self.raw, source_root=ROOT, inventory_path=self.path,
                                         prepare_transport=True)
            self.assertEqual(result["reason"], "policy_check_required")

    def test_changed_pin_never_returns_prepared(self):
        result = self.call([self.policy(), self.policy(KEY2)])
        self.assertEqual(result["reason"], "local_context_changed")
        self.assertEqual(result["exit_code"], 3)
        self.assertIsNone(result["transport_prepared"])

    def test_tampered_config_or_inventory_rejected(self):
        original = remote.prepare_ansible
        changes = ("StrictHostKeyChecking=yes", "GlobalKnownHostsFile=/dev/null",
                   "ProxyCommand=none", "ControlPath=none", "HostKeyAlgorithms=ssh-ed25519")
        for option in changes:
            with self.subTest(option=option):
                def tamper(folder, target, *, host_key):
                    path, env = original(folder, target, host_key=host_key)
                    config = Path(env["ANSIBLE_CONFIG"])
                    config.write_text(config.read_text().replace(option, option.split("=")[0] + "=bad"))
                    return path, env
                with patch.object(remote, "prepare_ansible", side_effect=tamper):
                    result = self.call([self.policy()])
                self.assertEqual(result["reason"], "local_transport_rejected")
                self.assertIs(result["transport_prepared"], False)
        def wrong_target(folder, target, *, host_key):
            return original(folder, {**target, "port": 22}, host_key=host_key)
        with patch.object(remote, "prepare_ansible", side_effect=wrong_target):
            self.assertEqual(self.call([self.policy()])["reason"], "local_transport_rejected")

    def test_wrong_key_and_private_mode_rejected(self):
        original = remote.prepare_ansible
        def wrong_key(folder, target, *, host_key):
            return original(folder, target, host_key=KEY2)
        def wrong_mode(folder, target, *, host_key):
            result = original(folder, target, host_key=host_key)
            (folder / "maintenance_known_hosts").chmod(0o644)
            return result
        for builder in (wrong_key, wrong_mode):
            with patch.object(remote, "prepare_ansible", side_effect=builder):
                self.assertEqual(self.call([self.policy()])["reason"], "local_transport_rejected")

    def test_local_io_failure_is_redacted(self):
        with patch.object(remote, "prepare_ansible", side_effect=OSError("private-path-123")):
            result = self.call([self.policy()])
        self.assertEqual(result["exit_code"], 5)
        self.assertEqual(result["reason"], "local_transport_unavailable")
        self.assertNotIn("private-path-123", json.dumps(result))

    def test_fingerprint_mismatch_denied_before_file_creation(self):
        with patch.object(remote, "prepare_ansible", side_effect=AssertionError("Must not prepare")):
            with self.assertRaises(inventory.InventoryError):
                scr_transport_preview.prepare(TARGET, {
                    "policy_matched": True, "_host_key": KEY,
                    "host_key_fingerprint": host_pin.fingerprint(KEY2),
                })


if __name__ == "__main__":
    unittest.main()
