"""Offline H05 evidence contracts; no native action or real target."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import apt_privileged, apt_preflight, apt_postcheck, remote, scr_h05_evidence
from test_apt_privileged import report, CONSTRAINTS


def baseline(available):
    return ("Filesystem 1B-blocks Used Available Use% Mounted on\n"
            f"/dev/fixture 1000 500 {available} 50% /\n")


class H05EvidenceTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name in ("subprocess.Popen", "socket.socket", "socket.getaddrinfo",
                     "socket.create_connection", "shutil.which"):
            stack.enter_context(patch(name, side_effect=AssertionError("External I/O forbidden")))
        for module, name in ((remote, "run_process"), (remote, "ansible_probe"),
                             (apt_privileged, "run"), (apt_preflight, "run"),
                             (apt_postcheck, "run")):
            stack.enter_context(patch.object(module, name, side_effect=AssertionError("Dispatch forbidden")))

    def call(self, raw=None, df=None, *, account="ops", constraints=CONSTRAINTS):
        result = scr_h05_evidence.inspect(json.dumps(report()) if raw is None else raw,
                                          df, expected_account=account,
                                          controller_constraints=constraints)
        for name in ("host_key_verified", "target_policy_verified", "caller_identity_verified",
                     "privileged_check_completed", "native_locks_verified", "target_contacted",
                     "dispatch_attempted", "execution_enabled", "approval_granted",
                     "apply_enabled", "changed"):
            self.assertIs(result[name], False, name)
        self.assertIsNone(result["verification_passed"])
        self.assertEqual(result["target_readiness"], "not_checked")
        self.assertEqual(result["evidence_mode"], "offline-h05-inspection")
        return result

    def test_exact_report_and_separate_baseline(self):
        result = self.call(df=baseline(70))
        self.assertEqual(result["status"], "consistent")
        self.assertIs(result["report_consistent"], True)
        self.assertIs(result["baseline_valid"], True)
        self.assertEqual(result["reported_decision"], "candidate")
        self.assertEqual(result["reported_effective_constraints"],
                         {"mount": "/", "trigger_max_available_bytes": 100,
                          "required_min_available_bytes": 250})
        self.assertIs(result["reported_baseline_condition_met"], False)
        self.assertIs(result["reported_baseline_above_trigger"], False)

    def test_both_policy_limits_and_boundary(self):
        raw = report()
        raw["data"]["trigger_max_available_bytes"] = 80
        raw["data"]["required_min_available_bytes"] = 150
        raw["data"]["observation"]["root_available_bytes"] = 80
        for value in (80, 81, 200):
            result = self.call(json.dumps(raw), baseline(value))
            self.assertEqual(result["reported_effective_constraints"],
                             {"mount": "/", "trigger_max_available_bytes": 80,
                              "required_min_available_bytes": 200})
            self.assertIs(result["reported_baseline_above_trigger"], value > 80)
            self.assertIs(result["reported_baseline_condition_met"], value >= 200)

    def test_missing_or_invalid_baseline_never_verifies(self):
        result = self.call()
        self.assertEqual(result["status"], "incomplete")
        self.assertIsNone(result["baseline_valid"])
        for raw in ("", "private-error", baseline(70) + "/dev/other 1000 500 70 50% /\n",
                    "x" * (scr_h05_evidence.MAX_BASELINE_BYTES + 1), "\ud800"):
            result = self.call(df=raw)
            self.assertEqual(result["reason"], "baseline_rejected")
            self.assertIs(result["baseline_valid"], False)
            self.assertIsNone(result["reported_baseline_condition_met"])

    def test_report_tampering_and_false_trust_rejected(self):
        for field, value in (("schema_version", True), ("helper_version", "other"),
                             ("helper_sha256", "0" * 64), ("caller_account", "other"),
                             ("caller_identity_verified", False), ("changed", True),
                             ("apply_enabled", True), ("approval_granted", True),
                             ("verification_passed", True), ("exit_code", False),
                             ("status", "ok")):
            with self.subTest(field=field):
                raw = report()
                raw[field] = value
                result = self.call(json.dumps(raw), baseline(1000))
                self.assertEqual(result["reason"], "delegated_report_rejected")
                self.assertIs(result["report_consistent"], False)
                self.assertIsNone(result["baseline_valid"])
        for field, value in (("target_policy_current", False), ("account_exists", False),
                             ("native_locks_obtained_during_check", False),
                             ("partial_empty_at_check", False), ("decision", "not_needed"),
                             ("trigger_max_available_bytes", True)):
            raw = report()
            raw["data"][field] = value
            self.assertEqual(self.call(json.dumps(raw))["reason"], "delegated_report_rejected")

    def test_invalid_input_and_unknown_keys(self):
        for raw in ("{}", "[]", "null", "x" * 16385, "\ud800",
                    '{"schema_version":1,"schema_version":1}',
                    json.dumps({**report(), "private": "do-not-echo"})):
            result = self.call(raw)
            self.assertEqual(result["reason"], "delegated_report_rejected")
            self.assertNotIn("do-not-echo", json.dumps(result))
        for account, constraints in (("root", CONSTRAINTS), ("*", CONSTRAINTS),
                ("ops", {**CONSTRAINTS, "mount": "/tmp"}),
                ("ops", {**CONSTRAINTS, "trigger_max_available_bytes": True}),
                ("ops", {**CONSTRAINTS, "required_min_available_bytes": 100})):
            self.assertEqual(self.call(account=account, constraints=constraints)["reason"],
                             "invalid_context")

    def test_baseline_sufficient_is_not_repair_success(self):
        result = self.call(df=baseline(300))
        self.assertEqual(result["status"], "consistent")
        self.assertIs(result["reported_baseline_condition_met"], True)
        self.assertIs(result["reported_baseline_above_trigger"], True)
        self.assertIsNone(result["verification_passed"])
        self.assertIs(result["changed"], False)

    def test_malformed_report_never_decodes_baseline(self):
        with patch.object(scr_h05_evidence.verifyctl, "filesystem_bytes",
                          side_effect=AssertionError("Baseline must not be used")):
            self.assertEqual(self.call("{}", baseline(300))["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
