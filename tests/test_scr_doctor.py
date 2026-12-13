"""Doctor reports local prerequisites without repair, execution or contact."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import scr_doctor as doctor, scr_cli, scr_h05_artifact, maintenance_policy, inventory, remote

ROOT = Path(__file__).resolve().parents[1]
READ_VERSION = doctor.installed_version


class DoctorTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo", "socket.create_connection"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for name in ("ansible_probe", "run_process", "executable"):
            stack.enter_context(patch.object(remote, name, side_effect=AssertionError("Dispatch forbidden")))
        stack.enter_context(patch.object(doctor.os, "getuid", return_value=1001))
        # Resource and policy reads are separately mocked below.
        stack.enter_context(patch.object(doctor.os, "geteuid", return_value=1001))
        stack.enter_context(patch.object(doctor, "installed_version", side_effect=lambda name:
                          {"sasd-controlled-remediation": "0.1.0.dev0", "PyYAML": "6.0.2"}.get(name)))
        stack.enter_context(patch.object(doctor.metadata, "distribution", return_value=SimpleNamespace(
            version="0.1.0.dev0", entry_points=[SimpleNamespace(group="console_scripts", name="scr", value="sasd_admin.scr_cli:main")])))
        stack.enter_context(patch.object(doctor.shutil, "which", return_value="/private/tool"))
        self.policy = stack.enter_context(patch.object(maintenance_policy, "load",
                                          side_effect=AssertionError("Policy read forbidden by default")))
        self.build = stack.enter_context(patch.object(scr_h05_artifact, "build", return_value=b"fixture"))

    def safe(self, result):
        for key in ("lab_ready", "native_accepted", "target_contacted", "dispatch_attempted",
                    "changed", "execution_enabled", "approval_granted"):
            self.assertIs(result[key], False)
        self.assertIsNone(result["verification_passed"])
        self.assertEqual(result["target_readiness"], "not_checked")
        self.assertNotIn("/private/tool", json.dumps(result))
        return result

    def test_invalid_metadata_is_not_a_traceback(self):
        for error in (OSError("private"), ValueError("private"), TypeError("private")):
            with patch.object(doctor.metadata, "version", side_effect=error):
                self.assertIsNone(READ_VERSION("PyYAML"))
        with patch.object(doctor.metadata, "version", return_value="private/path"):
            self.assertIsNone(READ_VERSION("PyYAML"))

    def test_default_no_policy_or_checkout_read(self):
        result = self.safe(doctor.inspect())
        self.assertEqual(result["checks"]["controller_policy"]["state"], "not_checked")
        self.assertEqual(result["checks"]["h05_resources"]["state"], "not_checked")
        self.assertEqual(result["checks"]["ssh"]["state"], "found")
        self.policy.assert_not_called()
        self.build.assert_not_called()

    def test_optional_resources_use_existing_validator(self):
        result = self.safe(doctor.inspect(source_root=ROOT))
        self.assertEqual(result["checks"]["h05_resources"]["state"], "ok")
        self.build.assert_called_once_with(ROOT)
        self.policy.assert_not_called()

    def test_missing_dependency_and_tools(self):
        with patch.object(doctor, "installed_version", return_value=None), \
             patch.object(doctor.shutil, "which", return_value=None):
            result = self.safe(doctor.inspect(source_root=ROOT))
        self.assertEqual(result["exit_code"], 3)
        self.assertEqual(result["checks"]["pyyaml"]["state"], "blocked")
        self.assertEqual(result["checks"]["ansible"]["state"], "missing")
        self.build.assert_not_called()

    def test_root_relative_and_bad_checkout(self):
        with patch.object(doctor.os, "getuid", return_value=0), patch.object(doctor.os, "geteuid", return_value=0):
            result = self.safe(doctor.inspect(source_root=ROOT, check_policy=True))
        self.assertEqual(result["checks"]["controller_identity"]["state"], "blocked")
        self.build.assert_not_called()
        self.policy.assert_not_called()
        self.assertEqual(doctor.inspect(source_root=".")["checks"]["h05_resources"]["state"], "blocked")
        self.build.side_effect = inventory.InventoryError("private-path-123")
        result = self.safe(doctor.inspect(source_root=ROOT, check_policy=True))
        self.assertEqual(result["checks"]["h05_resources"]["state"], "blocked")
        self.assertNotIn("private-path-123", json.dumps(result))
        self.policy.assert_not_called()

    def test_policy_explicit_and_redacted(self):
        with patch.object(doctor.os, "geteuid", return_value=1001), \
             patch.object(doctor.os, "getuid", return_value=1001), \
             patch("sasd_admin.playbook_catalog.load", return_value=({}, {})):
            for exc, state in ((FileNotFoundError("private"), "missing"),
                               (PermissionError("private"), "unreadable"),
                               (inventory.InventoryError("private"), "blocked"),
                               (None, "ok")):
                self.policy.side_effect = exc
                self.policy.return_value = ([{"approval_ref": "SECRET-FIXTURE"}], "secret-digest")
                result = self.safe(doctor.inspect(source_root=ROOT, check_policy=True))
                self.assertEqual(result["checks"]["controller_policy"]["state"], state)
                self.assertNotIn("SECRET-FIXTURE", json.dumps(result))
                self.assertNotIn("secret-digest", json.dumps(result))

    def test_cli_and_invalid_policy_option(self):
        with redirect_stdout(io.StringIO()) as out:
            rc = scr_cli.main(["doctor"])
        result = self.safe(json.loads(out.getvalue()))
        self.assertEqual(rc, result["exit_code"])
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            scr_cli.main(["doctor", "--check-policy"])
        self.assertEqual(exc.exception.code, 2)
        self.policy.assert_not_called()


if __name__ == "__main__":
    unittest.main()
