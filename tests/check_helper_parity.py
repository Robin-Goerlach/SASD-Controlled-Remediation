"""Compare check-only helper artifacts to the verified staged source snapshot.

Offline, unprivileged build functions only. Never invoke helper entry points,
install artifacts, contact a target, or interpret parity as authorization.
"""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "85f6cc7dd923f9dc6890c29cfc2139ef3f2cc124"
PACKAGE = Path("src/sasd_admin")
# Independent contract inventory; do not derive expected members from the
# builder under test. Package initializer bytes are intentionally frozen.
PROFILES = {
    "scratch_bundle": ("0.32.1", "scratch_target", ("apt_target", "apt_cleanup", "scratch_cleanup", "scratch_target")),
    "service_bundle": ("0.33.2", "service_helper", ("apt_target", "service_model", "service_target", "service_helper")),
    "log_reopen_bundle": ("0.34.3", "log_reopen_helper", ("apt_target", "log_reopen_probe", "log_reopen_holders", "log_reopen_helper")),
    "rpm_cache_bundle": ("0.35.3", "rpm_cache_helper", ("apt_target", "rpm_lock_evidence", "rpm_cache_helper")),
    "service_activation_bundle": ("0.36.1", "service_activation_helper", ("apt_target", "service_model", "service_target", "service_activation_target", "service_activation_helper")),
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git_bytes(root, path):
    return subprocess.check_output(
        ["git", "show", f"{SNAPSHOT}:{path.as_posix()}"], cwd=root, timeout=30
    )


def build(src, module):
    # Fresh interpreter and explicit import root: no ambient PYTHONPATH,
    # installed package or reuse of the other snapshot's modules.
    code = ("import importlib, sys; sys.path.insert(0, sys.argv[1]); "
            "sys.stdout.buffer.write(importlib.import_module("
            "'sasd_admin.' + sys.argv[2]).build())")
    return subprocess.check_output(
        [sys.executable, "-I", "-S", "-c", code, str(src), module], timeout=30
    )


def inspect_bundle(raw, version, entry, members, folder):
    expected = {"__main__.py": f"from sasd_admin.{entry} import main\nraise SystemExit(main())\n".encode(),
                "sasd_admin/__init__.py": ('"""Shared SASD administration toolbox."""\n'
                                           f'__version__ = "{version}"\n').encode()}
    expected.update({f"sasd_admin/{name}.py": (folder / f"{name}.py").read_bytes() for name in members})
    require(raw.startswith(b"#!/usr/bin/python3 -IS\n"), "Unexpected helper shebang")
    require(len(raw) <= 512 * 1024, "Oversized helper")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(archive.namelist() == sorted(expected), "Unexpected or duplicate archive members")
        require(not archive.comment, "Unexpected archive comment")
        for info in archive.infolist():
            require(info.date_time == (1980, 1, 1, 0, 0, 0)
                    and info.create_system == 3 and info.external_attr == 0o100644 << 16
                    and info.compress_type == zipfile.ZIP_STORED
                    and not info.extra and not info.comment, f"Metadata changed: {info.filename}")
            require(archive.read(info) == expected[info.filename], f"Member changed: {info.filename}")


def main(root=ROOT):
    manifest = json.loads((root / "docs/extraction-manifest.json").read_text(encoding="utf-8"))
    require(manifest["destination"]["verified_source_snapshot_commit"] == SNAPSHOT, "Snapshot changed")
    records = {r["destination_path"]: r for r in manifest["entries"] if r["destination_path"]}
    modules = {"__init__", "apt_target", *PROFILES}
    for _, _, members in PROFILES.values():
        modules.update(members)
    with tempfile.TemporaryDirectory(prefix="scr-helper-parity-") as temp:
        old = Path(temp) / PACKAGE
        old.mkdir(parents=True)
        current = root / PACKAGE
        for name in sorted(modules):
            path = PACKAGE / f"{name}.py"
            data = git_bytes(root, path)
            blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data,
                                usedforsecurity=False).hexdigest()
            require(records[path.as_posix()]["source_blob"] == blob, f"Source identity changed: {path}")
            (old / path.name).write_bytes(data)
        # H05 uses a standalone script, not a zipapp.
        original = (old / "apt_target.py").read_bytes()
        require(original == (current / "apt_target.py").read_bytes(), "APT helper differs")
        print("apt_target.py SHA256=" + hashlib.sha256(original).hexdigest())
        for module, (version, entry, members) in PROFILES.items():
            baseline = build(old.parent, module)
            require(baseline == build(old.parent, module), f"Non-reproducible baseline: {module}")
            candidate = build(current.parent, module)
            require(candidate == build(current.parent, module), f"Non-reproducible candidate: {module}")
            require(baseline == candidate, f"Artifact parity failed: {module}")
            inspect_bundle(candidate, version, entry, members, old)
            print(f"{module} SHA256={hashlib.sha256(candidate).hexdigest()}")
    print("Verified one standalone helper and five zipapp profiles; no helper executed.")


if __name__ == "__main__":
    main()
