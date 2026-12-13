"""Installed-package compatibility checks, no target contact (X02/X05/X08).

Run using the clean venv's Python -I, after installing the SCR wheel.
The historical installation/catalog tests are adapted to the intentional
absence of public legacy entry points. No application import after uninstall.
"""
import argparse
import base64
from datetime import datetime, timezone
from contextlib import ExitStack, redirect_stdout
import importlib.metadata
import importlib.util
import io
import json
from pathlib import Path
import sys
import sysconfig
import subprocess
import tempfile
import tomllib
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
DIST = "sasd-controlled-remediation"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def verify_no_legacy_commands():
    original = tomllib.loads((ROOT / "docs/reference/upstream-0.36.5/pyproject.toml.txt")
                             .read_text(encoding="utf-8"))
    scripts = original["project"]["scripts"]
    directory = Path(sysconfig.get_path("scripts"))
    require(len(scripts) == 51, "Historical script inventory changed")
    for name in scripts:
        require(not (directory / name).exists(), "Unexpected legacy CLI: " + name)
    print(f"No legacy script or alias present ({len(scripts)} checked).")


def no_external_io():
    stack = ExitStack()
    for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                 "socket.create_connection", "shutil.which"):
        stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
    return stack


def cli(builder, args):
    with redirect_stdout(io.StringIO()) as out:
        rc = builder(args)
    result = json.loads(out.getvalue())
    require(rc == result["exit_code"] == 0, "CLI did not return local success")
    return result


def installed():
    from sasd_admin import (inventory, playbookctl, verifyctl, cli_common, remote,
                            scr_preview, maintenance_policy, host_pin, scr_h05_evidence, apt_privileged, scr_result, scr_h05_artifact)
    import sasd_admin
    location = Path(sasd_admin.__file__).resolve()
    require(Path(sys.prefix).resolve() in location.parents, "Not using installed wheel")
    require(ROOT not in location.parents, "Using source checkout instead of wheel")
    entries = [(e.group, e.name, e.value) for e in importlib.metadata.distribution(DIST).entry_points]
    require(entries == [("console_scripts", "scr", "sasd_admin.scr_cli:main")],
            "Unexpected entry points")
    script = Path(sysconfig.get_path("scripts")) / "scr"
    require(script.is_file(), "Missing installed SCR command")
    help_result = subprocess.run([str(script), "--help"], capture_output=True, text=True, timeout=10)
    require(help_result.returncode == 0 and "transport-preview" in help_result.stdout
            and "build-review-artifact" in help_result.stdout, "Installed SCR help failed")
    denied = subprocess.run([str(script), "preview", "--source-root", str(ROOT),
                             "--inventory", "/private/hosts.yml"], input=b"{}",
                            capture_output=True, timeout=10)
    require(denied.returncode == 3 and scr_result.decode(denied.stdout,
            expected_exit_code=denied.returncode, expected_mode=scr_result.PREVIEW)["reason"] == "invalid_request",
            "Installed SCR command contract failed")
    local = subprocess.run([str(script), "doctor", "--source-root", str(ROOT)],
                           capture_output=True, timeout=15)
    health = json.loads(local.stdout)
    require(local.returncode == health["exit_code"]
            and health["checks"]["scr_entrypoint"]["state"] == "ok"
            and health["checks"]["h05_resources"]["state"] == "ok"
            and health["checks"]["controller_policy"]["state"] == "not_checked"
            and health["lab_ready"] is False and health["target_contacted"] is False,
            "Installed SCR doctor contract failed")
    print("Installed SCR doctor local prerequisites passed.")
    print("Installed SCR command help and request denial passed.")
    verify_no_legacy_commands()

    # Parser introspection must not read inventory or resolve targets.
    with no_external_io(), patch.object(cli_common, "select_target",
            side_effect=AssertionError("Target selection forbidden")), patch.object(
            cli_common, "resolve_path", side_effect=AssertionError("Inventory read forbidden")):
        namespace, parser = verifyctl.main(describe=True)
    require(namespace == "verify", "Unexpected verification namespace")
    commands = next(a.choices for a in parser._actions
                    if isinstance(a, argparse._SubParsersAction))
    require(len(commands) == 8, "Verification parser coverage changed")
    https = {a.dest: a for a in commands["https"]._actions}
    dns = {a.dest: a for a in commands["dns"]._actions}
    require(https["port"].required and https["port"].type is int,
            "HTTPS port contract changed")
    require(https["timeout"].default == 30, "Timeout default changed")
    require(isinstance(dns["expect_address"], argparse._AppendAction)
            and list(dns["kind"].choices) == ["A", "AAAA"], "DNS contract changed")

    # Catalog is explicitly supplied from a reviewed checkout, not embedded
    # or discovered in the wheel. No policy or inventory is read.
    with no_external_io(), patch.object(remote, "run_process",
            side_effect=AssertionError("Dispatch forbidden")):
        result = cli(playbookctl.main, ["--source-root", str(ROOT),
                                       "capabilities", "--format", "json"])
        data = result["data"]
        require(data["registered"] == 31 and data["diagnostic_runnable"] == 24
                and data["maintenance_runnable"] == 0, "Catalog contract changed")
        require(data["target_readiness"] == "not_checked"
                and result["target_contacted"] is False
                and result["execution_enabled"] is False
                and result["changed"] is False, "Capabilities not local-only")

        with tempfile.TemporaryDirectory(prefix="scr-installed-preview-") as directory:
            path = Path(directory) / "hosts.yml"
            path.write_bytes(inventory.serialize({
                "hosts": {"lab01": {"ansible_host": "192.0.2.1",
                                   "ansible_user": "ops"}}, "children": {}
            }, {}))
            result = cli(verifyctl.main, ["-i", str(path), "filesystem", "lab01",
                "--mount", "/", "--min-available-bytes", "100", "--dry-run",
                "--format", "json"])
            require(result["execution_mode"] == "preview"
                    and result["probe_invoked"] is False and result["changed"] is False
                    and result["data"]["verification_passed"] is None
                    and result["data"]["target_readiness"] == "not_checked",
                    "Installed preview contract changed")
    # The new SCR local preview uses the installed module and an explicit
    # synthetic inventory. No package entry point or target operation.
    with no_external_io(), tempfile.TemporaryDirectory(prefix="scr-request-preview-") as directory:
        path = Path(directory) / "hosts.yml"
        path.write_bytes(inventory.serialize({
            "hosts": {"lab01": {"ansible_host": "192.0.2.1", "ansible_user": "ops"}},
            "children": {"sasd_targets": {"hosts": {"lab01": None}}}
        }, {}))
        result = scr_preview.preview((ROOT / "examples/scr-preview-request.example.json").read_bytes(),
                                     source_root=ROOT, inventory_path=path)
        require(result["status"] == "planned" and result["exit_code"] == 0
                and result["local_validation_passed"] is True
                and result["approval_granted"] is False
                and result["target_contacted"] is False
                and result["policy_checked"] is False
                and result["verification_passed"] is None,
                "Installed SCR local preview contract failed")
        # Reuse the actual installed policy parser and evaluator, with only
        # administrator file read/UID/time supplied by synthetic fixtures.
        raw = (ROOT / "examples/scr-preview-request.example.json").read_bytes()
        grant = {
            "host": "lab01", "address": "192.0.2.1", "ssh_user": "ops",
            "ssh_port": 22, "controller_uid": 1001,
            "ssh_host_ed25519": base64.b64encode(host_pin.WIRE_PREFIX + b"x"*32).decode("ascii"),
            "playbook_id": result["operation"], "playbook_sha256": result["playbook_sha256"],
            "approval_ref": "SYNTHETIC-CI", "not_before_utc": "2026-12-10T00:00:00Z",
            "expires_at_utc": "2026-12-11T00:00:00Z",
            "constraints": result["requested_constraints"],
        }
        def policy_bytes(grants):
            return json.dumps({"schema_version": 2, "grants": grants}).encode()
        with patch.object(scr_preview, "controller_uid", return_value=1001), \
             patch.object(scr_preview, "utc_now", return_value=datetime(2026, 12, 10, 12, tzinfo=timezone.utc)), \
             patch.object(remote, "run_process", side_effect=AssertionError("Dispatch forbidden")):
            for grants, expected in (([grant], 0), ([], 3)):
                with patch.object(maintenance_policy, "read_policy", return_value=policy_bytes(grants)):
                    checked = scr_preview.preview(raw, source_root=ROOT, inventory_path=path,
                                                  check_policy=True)
                require(checked["exit_code"] == expected
                        and checked["policy_checked"] is True
                        and checked["policy_matched"] is bool(grants)
                        and checked["approval_granted"] is False
                        and checked["target_contacted"] is False
                        and checked["execution_enabled"] is False
                        and checked["verification_passed"] is None,
                        "Installed SCR local policy contract failed")
                require("SYNTHETIC-CI" not in json.dumps(checked)
                        and grant["ssh_host_ed25519"] not in json.dumps(checked),
                        "Private policy metadata exposed")
                with patch.object(maintenance_policy, "read_policy", return_value=policy_bytes(grants)):
                    prepared = scr_preview.preview(raw, source_root=ROOT, inventory_path=path,
                                                   check_policy=True, prepare_transport=True)
                for envelope, mode in ((checked, scr_result.POLICY), (prepared, scr_result.TRANSPORT)):
                    require(scr_result.decode(json.dumps(envelope).encode(), expected_exit_code=expected,
                                              expected_mode=mode) == envelope,
                            "Installed local result decoder rejected valid result")
                try:
                    scr_result.decode(json.dumps({**prepared, "approval_granted": True}).encode(),
                                      expected_exit_code=expected, expected_mode=scr_result.TRANSPORT)
                except scr_result.ResultError:
                    pass
                else:
                    raise AssertionError("Installed decoder accepted forged approval")
                require(prepared["exit_code"] == expected
                        and prepared["transport_prepared"] is (True if grants else None)
                        and prepared["host_key_verified"] is False
                        and prepared["target_contacted"] is False
                        and prepared["dispatch_attempted"] is False
                        and prepared["approval_granted"] is False
                        and prepared["execution_enabled"] is False
                        and prepared["verification_passed"] is None,
                        "Installed pinned transport preview failed")
                require(grant["ssh_host_ed25519"] not in json.dumps(prepared)
                        and "maintenance_known_hosts" not in json.dumps(prepared),
                        "Private transport metadata exposed")
    # Synthetic delegated report: even a valid report/digest and independent
    # df value cannot establish live identity or completed remediation.
    fixture = {
        "schema_version": 1, "helper_version": apt_privileged.HELPER_VERSION,
        "operation": "apt-cache-check", "changed": False, "apply_enabled": False,
        "approval_granted": False, "verification_passed": None,
        "caller_identity_verified": True, "caller_account": "ops",
        "helper_sha256": apt_privileged.expected_digest(), "status": "planned",
        "exit_code": 0, "data": {
            "decision": "candidate", "target_policy_current": True, "account_exists": True,
            "native_locks_obtained_during_check": True, "partial_empty_at_check": True,
            "observation": {"state": "observed", "root_available_bytes": 70,
                "root_filesystem": "ext4", "standard_cache": True, "same_root_mount": True,
                "writable_mount": True, "trusted_cache_directory": True, "package_count": 2,
                "package_allocated_bytes": 4096, "unexpected_entries": 0, "partial_inspected": False},
            "trigger_max_available_bytes": 80, "required_min_available_bytes": 250,
        },
    }
    with no_external_io(), patch.object(remote, "run_process",
                                       side_effect=AssertionError("Dispatch forbidden")):
        inspected = scr_h05_evidence.inspect(
            json.dumps(fixture), "Filesystem 1B-blocks Used Available Use% Mounted on\n/dev/fixture 1000 500 300 50% /\n",
            expected_account="ops", controller_constraints={
                "mount": "/", "trigger_max_available_bytes": 100, "required_min_available_bytes": 200})
    require(inspected["status"] == "consistent"
            and inspected["reported_baseline_condition_met"] is True
            and inspected["host_key_verified"] is False
            and inspected["target_policy_verified"] is False
            and inspected["verification_passed"] is None
            and inspected["approval_granted"] is False,
            "Installed offline H05 evidence contract failed")
    with no_external_io():
        first = scr_h05_artifact.build(ROOT)
        require(first == scr_h05_artifact.build(ROOT), "Installed artifact not reproducible")
        import zipfile
        with zipfile.ZipFile(io.BytesIO(first)) as archive:
            require(archive.namelist() == ["LICENSE", "apt-cache-check", "manifest.json"],
                    "Unexpected lab artifact contents")
            manifest = json.loads(archive.read("manifest.json"))
            require(archive.read("apt-cache-check") == (ROOT / "src/sasd_admin/apt_target.py").read_bytes()
                    and manifest["native_accepted"] is False and manifest["apply_enabled"] is False
                    and manifest["release_approved"] is False, "Lab artifact contract changed")
    print("Installed SCR deterministic H05 review artifact passed.")
    print("Installed SCR strict local result decoding and forged approval rejection passed.")
    print("Installed SCR offline H05 evidence inspection passed.")
    print("Installed SCR pinned transport preparation and default denial passed.")
    print("Installed SCR local policy match and default denial passed.")
    print("Installed SCR local preview passed.")
    print("Installed parser, local catalog, preview and single-entry-point contracts passed.")


def uninstalled():
    try:
        importlib.metadata.distribution(DIST)
    except importlib.metadata.PackageNotFoundError:
        pass
    else:
        raise AssertionError("Distribution remains after uninstall")
    require(importlib.util.find_spec("sasd_admin") is None,
            "Package namespace remains after uninstall")
    verify_no_legacy_commands()
    require(not (Path(sysconfig.get_path("scripts")) / "scr").exists(), "SCR command remains after uninstall")
    print("Uninstall removes the SCR distribution, command and package namespace.")


if __name__ == "__main__":
    require(sys.flags.isolated and sys.prefix != sys.base_prefix,
            "Use the isolated development venv Python -I")
    if sys.argv[1:] == ["--uninstalled"]:
        uninstalled()
    elif not sys.argv[1:]:
        installed()
    else:
        raise SystemExit("usage: check_installed_contracts.py [--uninstalled]")
