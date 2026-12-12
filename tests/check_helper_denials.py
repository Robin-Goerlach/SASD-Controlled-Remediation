"""Check actual standalone helper artifact argument refusals (X04/SEC-02).

Local unprivileged processes only, after source and byte-parity validation.
Never install an artifact or invoke a real privileged check. Valid check
arguments are exercised only with a non-root real and effective UID;
the inherited privilege gate precedes policy reads, locks and native I/O.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from check_helper_parity import ROOT, PACKAGE, PROFILES, build, inspect_bundle

# Independent contract: exact arguments, operation and root denial reason.
CONTRACTS = {
    "apt_target": ("0.31.3", "apt-cache-check",
                   (("--check",), ("--check-delegated",)),
                   "root_console_isolated_python_required"),
    "scratch_bundle": ("0.32.1", "scratch-check",
                       (("--check",), ("--check-delegated",)),
                       "root_console_isolated_python_required"),
    "service_bundle": ("0.33.2", "service-recovery-check",
                       (("--check-delegated",),), "root_isolated_python_required"),
    "log_reopen_bundle": ("0.34.3", "log-reopen-check",
                          (("--check-delegated",),), "root_isolated_python_required"),
    "rpm_cache_bundle": ("0.35.3", "rpm-cache-lock-check",
                         (("--check-dnf",), ("--check-zypper",)),
                         "root_isolated_python_required"),
    "service_activation_bundle": ("0.36.1", "service-activation-check",
                                  (("--check-delegated",),), "root_isolated_python_required"),
}
INVALID = ((), ("--apply",), ("--help",), ("--version",), ("--check=1",),
           ("--",), ("--check-delegated", "--apply"), ("--check-dnf", "--check-zypper"))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def verify_refusal(path, args, version, operation, reason, exit_code, directory):
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(path), *args],
        cwd=directory, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "HOME": str(directory)},
        capture_output=True, timeout=10, check=False,
    )
    label = f"{path.name} {args!r}"
    require(result.returncode == exit_code, label + ": unexpected exit")
    require(result.stderr == b"", label + ": unexpected stderr")
    require(len(result.stdout) <= 8192, label + ": oversized response")
    data = json.loads(result.stdout)
    expected = {
        "schema_version": 1, "helper_version": version, "operation": operation,
        "changed": False, "apply_enabled": False, "approval_granted": False,
        "verification_passed": None, "caller_identity_verified": False,
        "status": "blocked", "exit_code": exit_code, "data": {"reason": reason},
    }
    # Exact boolean/null types: Python's False == 0 is not sufficient.
    require(json.dumps(data, sort_keys=True) == json.dumps(expected, sort_keys=True),
            label + ": denial envelope mismatch")


def main():
    require(os.getuid() != 0 and os.geteuid() != 0 and os.getuid() == os.geteuid(),
            "Refusing to run helper argument tests as root or mismatched UID")
    require(set(CONTRACTS) == {"apt_target", *PROFILES}, "Missing helper contract")
    total = 0
    with tempfile.TemporaryDirectory(prefix="scr-denial-") as temp:
        directory = Path(temp)
        for name, (version, operation, valid, reason) in CONTRACTS.items():
            path = directory / (name + (".py" if name == "apt_target" else ".pyz"))
            if name == "apt_target":
                raw = (ROOT / PACKAGE / "apt_target.py").read_bytes()
            else:
                raw = build(ROOT / "src", name)
                inspect_bundle(raw, *PROFILES[name], ROOT / PACKAGE)
            path.write_bytes(raw)
            before = path.read_bytes()
            invalid = set(INVALID) | {a + ("--unexpected",) for a in valid}
            invalid |= {a + a for a in valid}
            invalid -= set(valid)
            for args in sorted(invalid):
                verify_refusal(path, args, version, operation,
                               "only_check_supported", 3, directory)
                total += 1
            for args in valid:
                verify_refusal(path, args, version, operation, reason, 7, directory)
                total += 1
            require(path.read_bytes() == before, "Artifact modified by refusal")
            path.unlink()
            require(not list(directory.iterdir()), "Unexpected local artifact")
            print(f"{name}: {len(invalid)} argument refusals, {len(valid)} privilege refusals passed")
    print(f"Six actual helper artifacts, {total} local refusal cases passed; no target or privileged check.")


if __name__ == "__main__":
    main()
