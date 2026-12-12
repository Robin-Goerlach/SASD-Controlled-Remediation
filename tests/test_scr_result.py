"""Versioned local result decoder; no live trust can enter this contract."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sasd_admin import scr_preview, scr_result

ROOT = Path(__file__).resolve().parents[1]


def fixture(mode=scr_result.PREVIEW, reason="local_validation_only"):
    # Synthetic results, independently specified rather than derived from
    # the decoder's state table.
    result = scr_preview.result_template()
    result.update(execution_mode=mode, status="planned", exit_code=0, reason=reason,
                  operation=scr_preview.OPERATION, target="lab01",
                  requested_constraints={"mount": "/", "trigger_max_available_bytes": 100,
                                         "required_min_available_bytes": 200},
                  catalog_sha256="a"*64, playbook_sha256="b"*64,
                  local_validation_passed=True)
    if mode != scr_result.PREVIEW:
        result.update(policy_checked=True, policy_valid=True,
                      policy_matched=True, request_constraints_match=True)
    if mode == scr_result.TRANSPORT:
        result["transport_prepared"] = True
    return result


def decode(result, *, code=0, mode=scr_result.PREVIEW):
    return scr_result.decode(json.dumps(result).encode(), expected_exit_code=code,
                             expected_mode=mode)


class ResultTests(unittest.TestCase):
    def test_three_local_success_modes(self):
        for mode, reason in ((scr_result.PREVIEW, "local_validation_only"),
                             (scr_result.POLICY, "local_policy_eligibility_only"),
                             (scr_result.TRANSPORT, "local_transport_preparation_only")):
            result = fixture(mode, reason)
            self.assertEqual(decode(result, mode=mode), result)

    def test_no_live_authority_flags(self):
        for field in ("host_key_verified", "target_contacted", "dispatch_attempted",
                      "changed", "execution_enabled", "approval_granted"):
            for value in (True, 0, None):
                with self.subTest(field=field, value=value), self.assertRaises(scr_result.ResultError):
                    decode({**fixture(), field: value})
        for field, value in (("verification_passed", False), ("verification_passed", True),
                             ("target_readiness", "observed"), ("apply_enabled", False),
                             ("policy_valid", True), ("private", "do-not-echo")):
            with self.assertRaisesRegex(scr_result.ResultError, "^invalid_local_result$"):
                decode({**fixture(), field: value})

    def test_exact_status_exit_mode_and_reason(self):
        for field, value in (("schema_version", True), ("schema_version", 2),
                             ("status", "ok"), ("status", "denied"),
                             ("exit_code", False), ("exit_code", 3),
                             ("reason", "local_policy_eligibility_only"),
                             ("reason", []), ("execution_mode", "offline-h05-inspection"),
                             ("execution_mode", "local-policy-check"),
                             ("local_validation_passed", 1), ("policy_checked", 0)):
            with self.subTest(field=field), self.assertRaises(scr_result.ResultError):
                decode({**fixture(), field: value})
        for code, mode in ((3, scr_result.PREVIEW), (False, scr_result.PREVIEW),
                           (0, scr_result.POLICY), (7, scr_result.PREVIEW)):
            with self.assertRaises(scr_result.ResultError):
                decode(fixture(), code=code, mode=mode)

    def test_typed_context_and_missing_fields(self):
        for field, value in (("request_id", "not-a-uuid"), ("request_id", "0"*36),
                             ("request_id", "00000000-0000-1000-8000-000000000000"),
                             ("operation", "*"), ("target", ["lab01"]), ("target", "*"),
                             ("catalog_sha256", "A"*64), ("playbook_sha256", None),
                             ("requested_constraints", {"mount": "/tmp"}),
                             ("requested_constraints", {"mount": "/", "trigger_max_available_bytes": True,
                                                         "required_min_available_bytes": 200})):
            with self.subTest(field=field), self.assertRaises(scr_result.ResultError):
                decode({**fixture(), field: value})
        for key in fixture():
            result = fixture()
            del result[key]
            with self.assertRaises(scr_result.ResultError):
                decode(result)

    def test_failure_state_does_not_inherit_success(self):
        result = fixture(scr_result.TRANSPORT, "local_context_changed")
        result.update(status="denied", exit_code=3, policy_matched=False,
                      request_constraints_match=None, transport_prepared=None)
        self.assertEqual(decode(result, code=3, mode=scr_result.TRANSPORT), result)
        for field, value in (("policy_matched", True), ("transport_prepared", True),
                             ("request_constraints_match", True), ("policy_valid", 1)):
            with self.assertRaises(scr_result.ResultError):
                decode({**result, field: value}, code=3, mode=scr_result.TRANSPORT)
        result = dict(scr_preview.result_template(), status="denied", exit_code=3, reason="invalid_request")
        self.assertEqual(decode(result, code=3), result)
        with self.assertRaises(scr_result.ResultError):
            decode({**result, "target": "lab01"}, code=3)

    def test_bounded_utf8_and_duplicate_keys(self):
        for raw in (b"", b"[]", b"null", b"\xff", b"{" * 8193,
                    b'{"schema_version":1,"schema_version":1}', b"[" * 8000):
            with self.subTest(raw=raw[:12]), self.assertRaisesRegex(scr_result.ResultError, "^invalid_local_result$"):
                scr_result.decode(raw, expected_exit_code=0, expected_mode=scr_result.PREVIEW)

    def test_cli_withholds_invalid_internal_result(self):
        result = {**fixture(), "approval_granted": True, "private": "do-not-echo"}
        with patch.object(scr_preview, "preview", return_value=result), \
             patch.object(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"{}"))), \
             redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            code = scr_preview.main(["--source-root", str(ROOT), "--inventory", "/tmp/hosts.yml"])
        self.assertEqual(code, 7)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "SCR local result contract rejected.\n")


if __name__ == "__main__":
    unittest.main()
