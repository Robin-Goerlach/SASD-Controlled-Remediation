"""Build the H05 Bookworm check-only review artifact (M3.4, SEC-02/07).

This is a local, unprivileged packaging operation, not an installer.
Only the frozen standalone helper, its original license and a fixed
manifest are included. No grants, sudoers, host data or executable zipapp.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import stat
import zipfile

from . import apt_privileged, inventory, playbook_catalog
from .apt_preflight import ID as OPERATION

PROFILE = "h05-bookworm-amd64-ext4-check-only-v1"
HELPER_SHA256 = "4f1bbd52167c26c80d86d96db89732122402e36079dbd3e2cd0c28f2c9d36f17"
LICENSE_BLOB = "ba0b0474209e8a8011d77515ae7cd125a9dba344"
FROZEN_SOURCE = "85f6cc7dd923f9dc6890c29cfc2139ef3f2cc124"
HELPER_PATH = "/usr/local/libexec/sasd/apt-cache-check"
MAX_INPUT = 512 * 1024


class ArtifactError(ValueError):
    """Fixed error; no caller paths or raw file content."""


def need(condition):
    if not condition:
        raise ArtifactError("artifact_rejected")


def read_bounded(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= MAX_INPUT)
        raw = stream.read(MAX_INPUT + 1)
        after = os.fstat(stream.fileno())
        need(before.st_size == len(raw) == after.st_size
             and before.st_mtime_ns == after.st_mtime_ns
             and before.st_ctime_ns == after.st_ctime_ns)
    need(0 < len(raw) <= MAX_INPUT)
    return raw


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def build(source_root):
    """Return deterministic ZIP bytes, without creating files or running tools.

    The reviewed source root supplies catalog and license. The helper is
    read from the executing package and must also match the source copy
    and independently pinned frozen digest; a hash is not a signature.
    """
    root = Path(source_root)
    need(root.is_absolute())
    helper = read_bounded(Path(__file__).with_name("apt_target.py"))
    need(digest(helper) == HELPER_SHA256
         and helper.startswith(b"#!/usr/bin/python3 -IS\n")
         and apt_privileged.HELPER_VERSION == "0.31.3")
    need(read_bounded(root / "src/sasd_admin/apt_target.py") == helper)
    license_bytes = read_bounded(root / "LICENSE")
    # Match the exact imported MIT notice (Git blob identity, not attestation).
    blob = hashlib.sha1(b"blob " + str(len(license_bytes)).encode("ascii") + b"\0" + license_bytes,
                        usedforsecurity=False).hexdigest()
    need(blob == LICENSE_BLOB)
    catalog, _ = playbook_catalog.load(root)
    row = playbook_catalog.exact(catalog, OPERATION)
    need(row["kind"] == "maintain" and row["execution_enabled"] is False
         and row["target_group"] == "sasd_targets")
    manifest = {
        "schema_version": 1,
        "profile": PROFILE,
        "operation": OPERATION,
        "frozen_helper_source_commit": FROZEN_SOURCE,
        "catalog_sha256": catalog["catalog_sha256"],
        "playbook_sha256": row["sha256"],
        "target_profile": {"distribution": "Debian", "major": 12,
                           "architecture": "amd64", "root_filesystem": "ext4"},
        "helper": {"member": "apt-cache-check", "version": "0.31.3",
                   "sha256": HELPER_SHA256, "bytes": len(helper),
                   "intended_installed_path": HELPER_PATH,
                   "intended_installed_mode": "0755", "intended_owner_uid": 0,
                   "delegated_argument": "--check-delegated"},
        "license_sha256": digest(license_bytes),
        "native_accepted": False, "release_approved": False,
        "apply_enabled": False, "installation_performed": False,
        "privilege_configuration_included": False,
    }
    members = {
        "LICENSE": license_bytes,
        "apt-cache-check": helper,
        "manifest.json": (json.dumps(manifest, ensure_ascii=True, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False) + "\n").encode("ascii"),
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, raw in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            # Deliberately non-executable staging files, not install modes.
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED
            archive.writestr(info, raw)
    return output.getvalue()


def main(argv=None):
    """Write one new private ZIP only; never overwrite or install."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--output", required=True, help="New absolute staging ZIP path")
    args = parser.parse_args(argv)
    try:
        # Never use a privileged process or setuid context for staging.
        need(os.getuid() == os.geteuid() and os.getuid() > 0)
        output = Path(args.output)
        need(output.is_absolute() and output.suffix == ".zip")
        raw = build(args.source_root)
        fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
    except (inventory.InventoryError, OSError, ValueError, TypeError, KeyError, RecursionError):
        print("H05 review artifact unavailable or rejected.", file=sys.stderr)
        return 3
    print(json.dumps({"profile": PROFILE, "artifact_sha256": digest(raw),
                      "bytes": len(raw), "installation_performed": False,
                      "release_approved": False, "apply_enabled": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
