"""Local-only SCR v1 contract; all target/privileged I/O forbidden."""
from contextlib import ExitStack, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import apt_preflight, inventory, maintenance_policy, remote, scr_preview

from sasd_admin import scr_result

ROOT = Path(__file__).resolve().parents[1]


def request(**changes):
    return json.dumps({
        "schema_version": 1,
        "operation": apt_preflight.ID,
        "target": "lab01",
        "parameters": {
            "mount": "/", "trigger_max_available_bytes": 100,
            "required_min_available_bytes": 200,
        },
        **changes,
    }).encode()


def forbidden_io():
    stack = ExitStack()
    for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                 "socket.create_connection", "shutil.which"):
        stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
    for module, name in ((remote, "run_process"), (remote, "ansible_probe"),
                         (maintenance_policy, "load"), (apt_preflight, "run")):
        stack.enter_context(patch.object(module, name, side_effect=AssertionError("Forbidden")))
    return stack


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "hosts.yml"
        self.path.write_bytes(inventory.serialize({
            "hosts": {
                "lab01": {"ansible_host": "192.0.2.1", "ansible_user": "ops"},
                "outside": {"ansible_host": "192.0.2.2", "ansible_user": "ops"},
                "root01": {"ansible_host": "192.0.2.3", "ansible_user": "root"},
            },
            "children": {"sasd_targets": {"hosts": {"lab01": None, "root01": None}}},
        }, {"off01": {"variables": {"ansible_user": "ops"}, "groups": ["sasd_targets"]}}))

    def call(self, raw, root=ROOT, path=None):
        with forbidden_io():
            result = scr_preview.preview(raw, source_root=root,
                                         inventory_path=self.path if path is None else path)
        self.assertEqual(scr_result.decode(json.dumps(result).encode(),
                                          expected_exit_code=result["exit_code"],
                                          expected_mode="local-preview"), result)
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["execution_mode"], "local-preview")
        for key in ("policy_checked", "host_key_verified", "target_contacted",
                    "dispatch_attempted", "changed", "execution_enabled",
                    "approval_granted"):
            self.assertIs(result[key], False, key)
        self.assertIsNone(result["verification_passed"])
        self.assertEqual(result["target_readiness"], "not_checked")
        self.assertNotIn("192.0.2.", json.dumps(result))
        return result

    def test_recursive_local_prerequisite_fails_closed(self):
        with patch.object(scr_preview, "local_context",
                          side_effect=RecursionError("private-error")):
            result = self.call(request())
        self.assertEqual(result["reason"], "local_prerequisite_rejected")
        self.assertEqual(result["exit_code"], 3)
        self.assertNotIn("private-error", json.dumps(result))

    def test_valid_local_request(self):
        result = self.call(request())
        self.assertEqual((result["status"], result["exit_code"]), ("planned", 0))
        self.assertIs(result["local_validation_passed"], True)
        self.assertEqual(result["target"], "lab01")
        self.assertEqual(result["operation"], apt_preflight.ID)
        self.assertEqual(result["requested_constraints"]["required_min_available_bytes"], 200)
        for key in ("catalog_sha256", "playbook_sha256"):
            self.assertRegex(result[key], r"^[0-9a-f]{64}$")
        self.assertNotIn("effective_constraints", result)

    def test_invalid_requests_do_not_read_inventory_or_catalog(self):
        cases = [
            b"", b"[]", b"null", b"\xff", b"{" * 9000,
            b'{"schema_version":1,"schema_version":1}',
            request(schema_version=True), request(schema_version=2),
            request(operation="*"), request(operation="maintain/services/failed-service-recovery"),
            request(target=["lab01"]), request(target="*"), request(target="lab01,root01"),
            request(approval_granted=True), request(parameters={}),
            request(parameters={"mount": "/", "trigger_max_available_bytes": True,
                                "required_min_available_bytes": 200}),
            request(parameters={"mount": "/", "trigger_max_available_bytes": 200,
                                "required_min_available_bytes": 200}),
            request(parameters={"mount": "/tmp", "trigger_max_available_bytes": 100,
                                "required_min_available_bytes": 200}),
            request(parameters={"mount": "/", "trigger_max_available_bytes": -1,
                                "required_min_available_bytes": 2**64}),
            request(parameters={"mount": "/", "trigger_max_available_bytes": 1,
                                "required_min_available_bytes": float("inf")}),
        ]
        with patch.object(scr_preview.playbook_catalog, "load",
                          side_effect=AssertionError("catalog read forbidden")), \
             patch.object(remote, "select_target",
                          side_effect=AssertionError("inventory read forbidden")):
            for raw in cases:
                with self.subTest(raw=raw[:64]):
                    result = self.call(raw)
                    self.assertEqual((result["status"], result["exit_code"]), ("denied", 3))
                    self.assertEqual(result["reason"], "invalid_request")
                    self.assertIs(result["local_validation_passed"], False)
                    self.assertIsNone(result["target"])

    def test_target_rejections(self):
        for target in ("outside", "root01", "off01", "unknown", "sasd_targets"):
            with self.subTest(target=target):
                result = self.call(request(target=target))
                self.assertEqual(result["exit_code"], 3)
                self.assertIs(result["local_validation_passed"], False)
                self.assertIsNone(result["target"])

    def test_untrusted_or_missing_local_prerequisite(self):
        self.path.chmod(0o666)
        result = self.call(request())
        self.assertNotEqual(result["exit_code"], 0)
        self.path.chmod(0o600)
        for root, path in ((ROOT, Path("hosts.yml")), (Path("relative"), self.path),
                           (ROOT, self.path.with_name("missing.yml"))):
            with self.subTest(root=root, path=path):
                self.assertNotEqual(self.call(request(), root=root, path=path)["exit_code"], 0)

    def test_no_private_error_or_mutation(self):
        with patch.object(remote, "select_target",
                          side_effect=inventory.InventoryError("private-evidence-1234")):
            result = self.call(request())
        self.assertNotIn("private-evidence", json.dumps(result))
        original = self.path.read_bytes()
        self.call(request())
        self.assertEqual(self.path.read_bytes(), original)

    def test_cli_returns_structured_result(self):
        for raw, expected in ((request(), 0), (b"x" * (scr_preview.MAX_REQUEST_BYTES + 1), 3)):
            with self.subTest(expected=expected), forbidden_io(), \
                 patch.object(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw))), \
                 redirect_stdout(io.StringIO()) as out:
                rc = scr_preview.main(["--source-root", str(ROOT), "--inventory", str(self.path)])
            self.assertEqual(rc, expected)
            result = json.loads(out.getvalue())
            self.assertEqual(result["exit_code"], expected)
            self.assertIs(result["target_contacted"], False)


if __name__ == "__main__":
    unittest.main()
