"""Public development CLI dispatch is a fixed local-only allowlist."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import scr_cli, scr_preview, scr_h05_artifact, scr_result, remote

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for name in ("ansible_probe", "run_process", "executable"):
            stack.enter_context(patch.object(remote, name, side_effect=AssertionError("Dispatch forbidden")))

    def test_fixed_mode_forwarding(self):
        for command, extra in (("preview", []), ("policy-check", ["--check-policy"]),
                               ("transport-preview", ["--check-policy", "--prepare-transport"])):
            with self.subTest(command=command), patch.object(scr_preview, "main", return_value=3) as preview, \
                 patch.object(scr_h05_artifact, "main", side_effect=AssertionError("Not allowed")):
                rc = scr_cli.main([command, "--source-root", "/reviewed", "--inventory", "/private/hosts.yml"])
                self.assertEqual(rc, 3)
                preview.assert_called_once_with(["--source-root=/reviewed",
                                                 "--inventory=/private/hosts.yml", *extra])

    def test_artifact_only_forwarding(self):
        with patch.object(scr_h05_artifact, "main", return_value=0) as build, \
             patch.object(scr_preview, "main", side_effect=AssertionError("Not allowed")):
            self.assertEqual(scr_cli.main(["build-review-artifact", "--source-root", "/reviewed",
                                          "--output", "/private/h05.zip"]), 0)
        build.assert_called_once_with(["--source-root=/reviewed", "--output=/private/h05.zip"])

    def test_no_remote_or_legacy_commands_or_unknown_flags(self):
        cases = [[], ["apply"], ["run"], ["maintenance-check"], ["playbookctl"],
                 ["preview", "--source-root", "/reviewed"], ["preview", "--source", "/reviewed",
                 "--inventory", "/private/hosts.yml"], ["preview", "--source-root", "/reviewed",
                 "--inventory", "/private/hosts.yml", "--check-policy"],
                 ["policy-check", "--source-root", "/reviewed", "--inventory", "/private/hosts.yml",
                 "--policy", "/tmp/other.json"]]
        with patch.object(scr_preview, "main", side_effect=AssertionError("Not allowed")), \
             patch.object(scr_h05_artifact, "main", side_effect=AssertionError("Not allowed")), \
             redirect_stderr(io.StringIO()):
            for args in cases:
                with self.subTest(args=args), self.assertRaises(SystemExit) as exc:
                    scr_cli.main(args)
                self.assertEqual(exc.exception.code, 2)

    def test_help_version_do_not_dispatch(self):
        with patch.object(scr_preview, "main", side_effect=AssertionError("Not allowed")), \
             patch.object(scr_h05_artifact, "main", side_effect=AssertionError("Not allowed")), \
             patch.object(scr_cli, "version", return_value="0.1.0.dev0"):
            for args in (["--help"], ["--version"], ["transport-preview", "--help"]):
                with redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit) as exc:
                    scr_cli.main(args)
                self.assertEqual(exc.exception.code, 0)
                self.assertTrue(out.getvalue())

    def test_real_request_denial_retains_contract(self):
        for command, mode in (("preview", scr_result.PREVIEW), ("policy-check", scr_result.POLICY),
                              ("transport-preview", scr_result.TRANSPORT)):
            with patch.object(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"{}"))), \
                 redirect_stdout(io.StringIO()) as out:
                rc = scr_cli.main([command, "--source-root", str(ROOT), "--inventory", "/private/hosts.yml"])
            result = scr_result.decode(out.getvalue().encode(), expected_exit_code=rc, expected_mode=mode)
            self.assertEqual(rc, 3)
            self.assertEqual(result["reason"], "invalid_request")

    def test_option_looking_value_not_reparsed_as_flag(self):
        with patch.object(scr_preview, "main", return_value=3) as preview:
            self.assertEqual(scr_cli.main(["preview", "--source-root=--check-policy",
                                          "--inventory=/private/hosts.yml"]), 3)
        preview.assert_called_once_with(["--source-root=--check-policy", "--inventory=/private/hosts.yml"])


if __name__ == "__main__":
    unittest.main()
