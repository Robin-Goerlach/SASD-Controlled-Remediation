"""Read-only local SCR prerequisites (M3.4, NFR-04/08).

No subprocesses, sockets, target selection, privilege changes or repairs.
Tool discovery is presence only; metadata and hashes are not attestation.
The fixed controller policy is read only after an explicit operator flag.
"""
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import re
import shutil
import sys
import sysconfig

DIST = "sasd-controlled-remediation"
VERSION_PATTERN = re.compile(r"[0-9][0-9A-Za-z.+!-]{0,63}\Z")


def installed_version(name):
    """Bound and sanitize package metadata; do not import the dependency."""
    try:
        value = metadata.version(name)
    except (metadata.PackageNotFoundError, OSError, ValueError, TypeError, UnicodeError):
        return None
    return value if isinstance(value, str) and VERSION_PATTERN.fullmatch(value) else None


def inspect(*, source_root=None, check_policy=False):
    """Report local observations, never a permission or target-readiness token."""
    checks = {}

    def record(name, state, hint, **details):
        checks[name] = {"state": state, "hint": hint, **details}

    linux = sys.platform.startswith("linux")
    python_ok = sys.version_info[:2] >= (3, 9)
    record("controller_os", "ok" if linux else "blocked",
           "Use a reviewed Linux controller.")
    record("python", "ok" if python_ok else "blocked",
           "Declared minimum Python 3.9; CI reference Python 3.12, this check does not establish support for other versions.",
           version=".".join(str(v) for v in sys.version_info[:3]))
    identity = linux and os.getuid() == os.geteuid() and os.getuid() > 0
    record("controller_identity", "ok" if identity else "blocked",
           "Use a non-root controller with identical real and effective UID.")

    isolated = sys.prefix != sys.base_prefix
    record("virtual_environment", "ok" if isolated else "warning",
           "Use a dedicated non-root virtual environment.")
    release = installed_version(DIST)
    record("scr_distribution", "ok" if release else "blocked",
           "Install the reviewed SCR development wheel in the dedicated environment.",
           version=release)
    yaml_version = installed_version("PyYAML")
    # Only ordinary final 6.x releases are classified as matching here.
    yaml_ok = bool(yaml_version and re.fullmatch(r"6(?:\.[0-9]+)+", yaml_version))
    record("pyyaml", "ok" if yaml_ok else "blocked",
           "Review/install the declared PyYAML >=6,<7 dependency; prereleases are not checked.",
           version=yaml_version)

    # Metadata and entry point are separate from runtime resource consistency.
    entry_ok = False
    if release:
        try:
            dist = metadata.distribution(DIST)
            entries = [(e.group, e.name, e.value) for e in dist.entry_points]
            script = Path(sysconfig.get_path("scripts")) / "scr"
            entry_ok = (entries == [("console_scripts", "scr", "sasd_admin.scr_cli:main")]
                        and script.is_file() and os.access(script, os.X_OK))
        except (OSError, ValueError, TypeError, metadata.PackageNotFoundError):
            pass
    record("scr_entrypoint", "ok" if entry_ok else "blocked",
           "Review wheel installation and the single SCR console entry.")

    for name in ("ansible", "ssh"):
        try:
            present = shutil.which(name) is not None
        except (OSError, ValueError):
            present = False
        record(name, "found" if present else "missing",
               "Review executable origin and version before any approved lab use; not executed.")
    ansible_version = installed_version("ansible-core")
    record("ansible_core_metadata", "found" if ansible_version else "missing",
           "CI tests ansible-core >=2.19,<2.22; executable version/compatibility not established.",
           version=ansible_version)

    record("h05_resources", "not_checked", "Supply an absolute reviewed --source-root to compare helper and catalog.")
    record("controller_policy", "not_checked", "Use --check-policy with --source-root for explicit local policy inspection.")
    if source_root is not None:
        if not (linux and identity and python_ok and yaml_ok):
            record("h05_resources", "blocked", "Resolve controller prerequisites before reading the reviewed checkout.")
        elif not Path(source_root).is_absolute():
            record("h05_resources", "blocked", "Use an absolute reviewed source root.")
        else:
            try:
                from . import scr_h05_artifact, inventory
            except (ImportError, OSError, RuntimeError):
                record("h05_resources", "blocked", "Review the installed package and dependencies.")
            else:
                try:
                    # In-memory only; use the existing frozen-helper, license
                    # and catalog checks without creating a staging file.
                    scr_h05_artifact.build(source_root)
                except (inventory.InventoryError, OSError, ValueError, TypeError, KeyError, RecursionError):
                    record("h05_resources", "blocked", "Review checkout and frozen helper consistency.")
                else:
                    record("h05_resources", "ok",
                           "Helper, license and catalog checks passed; checkout provenance remains an operator responsibility.")
    # Keep specific failure handling outside the import branch; no raw
    # policy bytes, counts, addresses, fingerprints, paths or exceptions.
    if check_policy:
        if checks["h05_resources"]["state"] != "ok":
            record("controller_policy", "blocked", "Review local H05 resources before checking policy.")
        else:
            from . import maintenance_policy, playbook_catalog, inventory
            try:
                catalog, _ = playbook_catalog.load(Path(source_root))
                maintenance_policy.load(catalog)
            except FileNotFoundError:
                record("controller_policy", "missing", "Administrator review required; no policy is created.")
            except PermissionError:
                record("controller_policy", "unreadable", "Administrator must review intended read access; do not run SCR as root.")
            except (inventory.InventoryError, OSError, ValueError, TypeError, KeyError, RecursionError):
                record("controller_policy", "blocked", "Administrator must review the fixed policy and catalog.")
            else:
                record("controller_policy", "ok", "Fixed policy parsed with trust checks; no grant eligibility evaluated.")

    required = ("controller_os", "python", "controller_identity", "scr_distribution", "pyyaml", "scr_entrypoint")
    blocked = any(checks[name]["state"] != "ok" for name in required)
    blocked |= source_root is not None and checks["h05_resources"]["state"] != "ok"
    blocked |= check_policy and checks["controller_policy"]["state"] != "ok"
    return {
        "schema_version": 1, "execution_mode": "local-doctor",
        "status": "blocked" if blocked else "inspected",
        "exit_code": 3 if blocked else 0,
        "checks": checks, "target_readiness": "not_checked",
        "lab_ready": False, "native_accepted": False, "target_contacted": False,
        "dispatch_attempted": False, "changed": False, "execution_enabled": False,
        "approval_granted": False, "verification_passed": None,
    }


def main(*, source_root=None, check_policy=False):
    report = inspect(source_root=source_root, check_policy=check_policy)
    print(json.dumps(report, ensure_ascii=True, sort_keys=True, allow_nan=False))
    return report["exit_code"]
