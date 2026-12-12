"""Verify the development wheel's exact runtime source resources (X03/X08).

No package import, target access, or privileged execution. The inherited
controller explicitly uses a separate reviewed source root for catalog
and playbooks; this check does not claim that a wheel alone runs SCR.
"""
from pathlib import Path, PurePosixPath
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Some Python files are read as text or run by fixed path at runtime.
# Do not replace these with pyc-only distribution or silently omit them.
RESOURCE_FILES = frozenset({
    "sasd_admin/apt_target.py",
    "sasd_admin/log_reopen_probe.py",
    "sasd_admin/rpm_cache_target.py",
    "sasd_admin/http_probe.py",
    "sasd_admin/tls_probe.py",
    "sasd_admin/callbacks/__init__.py",
    "sasd_admin/callbacks/sasd_playbook.py",
    "sasd_admin/callbacks/sasd_result.py",
})


def source_members(root):
    source = root / "src"
    return {
        p.relative_to(source).as_posix(): p.read_bytes()
        for p in (source / "sasd_admin").rglob("*.py")
    }


def validate_wheel(path, expected, required=RESOURCE_FILES):
    """Compare every runtime member, rejecting extra or missing content."""
    errors = set()
    for name in sorted(required - set(expected)):
        errors.add(f"Required source resource absent: {name}")
    with zipfile.ZipFile(path) as wheel:
        names = wheel.namelist()
        if len(names) != len(set(names)):
            errors.add("Duplicate wheel member")
        for name in names:
            parts = PurePosixPath(name).parts
            if (not parts or name.startswith("/") or "\\" in name
                    or any(p in {"..", "."} for p in name.split("/"))):
                errors.add("Unsafe wheel member path")
        actual = {name for name in names if name.startswith("sasd_admin/")}
        for name in sorted(set(expected) - actual):
            errors.add(f"Missing runtime member: {name}")
        for name in sorted(actual - set(expected)):
            errors.add(f"Unexpected runtime member: {name}")
        for name in sorted(set(expected) & actual):
            if wheel.read(name) != expected[name]:
                errors.add(f"Changed runtime member: {name}")
        for name in names:
            # No unrelated packages, catalog, playbooks or CLI script payloads.
            if name in actual:
                continue
            parts = PurePosixPath(name).parts
            if len(parts) != 2 or not parts[0].endswith(".dist-info"):
                errors.add(f"Unexpected non-package wheel member: {name}")
            elif parts[1] == "entry_points.txt":
                errors.add("Unexpected installed entry-point metadata")
    return sorted(errors)


class WheelTests(unittest.TestCase):
    def check_members(self, members, expected, required=frozenset()):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fixture.whl"
            with zipfile.ZipFile(path, "w") as archive:
                for name, data in members.items():
                    archive.writestr(name, data)
            return validate_wheel(path, expected, required)

    def test_exact_package(self):
        expected = {"sasd_admin/probe.py": b"pass"}
        self.assertEqual(self.check_members(
            {**expected, "fixture.dist-info/METADATA": b"metadata"}, expected
        ), [])

    def test_missing_resource(self):
        expected = {"sasd_admin/probe.py": b"pass"}
        self.assertTrue(self.check_members({}, expected))

    def test_missing_source_resource(self):
        self.assertTrue(self.check_members({}, {}, frozenset({"sasd_admin/probe.py"})))

    def test_changed_bytes(self):
        self.assertTrue(self.check_members(
            {"sasd_admin/probe.py": b"changed"}, {"sasd_admin/probe.py": b"pass"}
        ))

    def test_extra_payload_and_entrypoint(self):
        self.assertEqual(len(self.check_members({
            "sasd_admin/extra.py": b"pass",
            "playbooks/extra.yml": b"[]",
            "fixture.dist-info/entry_points.txt": b"[console_scripts]",
        }, {})), 3)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_wheel_resources.py WHEEL")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(WheelTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    expected = source_members(ROOT)
    errors = validate_wheel(Path(sys.argv[1]), expected)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {len(expected)} exact Python wheel members and "
          f"{len(RESOURCE_FILES)} required runtime source resources.")
    print("No legacy CLI entry points or external catalog/playbook payload installed.")


if __name__ == "__main__":
    main()
