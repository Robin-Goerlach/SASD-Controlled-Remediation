"""Deterministic H05 staging artifact, never a deployment."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import scr_h05_artifact as artifact, inventory, remote

ROOT = Path(__file__).resolve().parents[1]


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        stack.enter_context(patch.object(remote, "ansible_probe",
                                        side_effect=AssertionError("Dispatch forbidden")))
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "h05.zip"

    def test_exact_deterministic_artifact_and_manifest(self):
        first = artifact.build(ROOT)
        self.assertEqual(first, artifact.build(ROOT))
        with zipfile.ZipFile(io.BytesIO(first)) as archive:
            self.assertEqual(archive.namelist(), ["LICENSE", "apt-cache-check", "manifest.json"])
            self.assertEqual(archive.read("LICENSE"), (ROOT / "LICENSE").read_bytes())
            helper = archive.read("apt-cache-check")
            self.assertEqual(helper, (ROOT / "src/sasd_admin/apt_target.py").read_bytes())
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["helper"]["sha256"], artifact.HELPER_SHA256)
            self.assertEqual(manifest["helper"]["sha256"], artifact.digest(helper))
            self.assertEqual(manifest["target_profile"], {"distribution": "Debian",
                             "major": 12, "architecture": "amd64", "root_filesystem": "ext4"})
            for flag in ("native_accepted", "release_approved", "apply_enabled",
                         "installation_performed", "privilege_configuration_included"):
                self.assertIs(manifest[flag], False)
            for info in archive.infolist():
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(info.external_attr, 0o100644 << 16)
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)

    def test_helper_or_license_mismatch_rejected(self):
        original = artifact.read_bounded
        for filename in ("apt_target.py", "LICENSE"):
            with self.subTest(filename=filename), patch.object(
                    artifact, "read_bounded",
                    side_effect=lambda path: original(path) + b"x" if path.name == filename else original(path)):
                with self.assertRaises(artifact.ArtifactError):
                    artifact.build(ROOT)

    def test_relative_checkout_rejected(self):
        with self.assertRaises(artifact.ArtifactError):
            artifact.build(Path("."))

    def test_catalog_must_keep_execution_disabled(self):
        original = artifact.playbook_catalog.exact
        with patch.object(artifact.playbook_catalog, "exact",
                          side_effect=lambda catalog, operation:
                          {**original(catalog, operation), "execution_enabled": True}):
            with self.assertRaises(artifact.ArtifactError):
                artifact.build(ROOT)

    def test_nonregular_input_refused_without_blocking(self):
        fifo = self.path.with_name("fifo")
        os.mkfifo(fifo)
        with self.assertRaises(artifact.ArtifactError):
            artifact.read_bounded(fifo)
        link = self.path.with_name("link")
        link.symlink_to(ROOT / "LICENSE")
        with self.assertRaises(OSError):
            artifact.read_bounded(link)

    def test_cli_catalog_error_is_redacted(self):
        with patch.object(artifact.playbook_catalog, "load",
                          side_effect=inventory.InventoryError("private-error")):
            rc, out, err = self.cli()
        self.assertEqual(rc, 3)
        self.assertEqual(out, "")
        self.assertNotIn("private-error", err)
        self.assertFalse(self.path.exists())

    def cli(self, output=None, uid=1001, effective=1001):
        with patch.object(artifact.os, "getuid", return_value=uid), \
             patch.object(artifact.os, "geteuid", return_value=effective), \
             redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            rc = artifact.main(["--source-root", str(ROOT), "--output",
                                str(self.path if output is None else output)])
        return rc, out.getvalue(), err.getvalue()

    def test_cli_exclusive_private_file_no_overwrite(self):
        rc, output, _ = self.cli()
        self.assertEqual(rc, 0)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        raw = self.path.read_bytes()
        self.assertEqual(json.loads(output)["artifact_sha256"], artifact.digest(raw))
        self.assertEqual(self.cli()[0], 3)
        self.assertEqual(self.path.read_bytes(), raw)

    def test_cli_root_setuid_relative_and_symlink_refused(self):
        for uid, effective in ((0, 0), (1001, 1002)):
            self.assertEqual(self.cli(uid=uid, effective=effective)[0], 3)
            self.assertFalse(self.path.exists())
        self.assertEqual(self.cli(output="relative.zip")[0], 3)
        original = self.path.with_name("protected")
        original.write_bytes(b"untouched")
        self.path.symlink_to(original)
        self.assertEqual(self.cli()[0], 3)
        self.assertEqual(original.read_bytes(), b"untouched")


if __name__ == "__main__":
    unittest.main()
