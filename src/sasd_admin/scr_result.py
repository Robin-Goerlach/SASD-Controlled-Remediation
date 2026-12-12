"""Strict consumer contract for SCR v1 local results (FR-18, NFR-01).

A valid message is not a trusted observation, authenticated peer, grant
or future execution token. Only the three explicitly local modes are
accepted. A live or offline-evidence protocol must use a separate contract.
"""
import json
import re
import uuid

from . import inventory, maintenance_policy
from .apt_preflight import ID as OPERATION

MAX_RESULT_BYTES = 8192
MAX_UINT64 = 2**64 - 1
PREVIEW = "local-preview"
POLICY = "local-policy-check"
TRANSPORT = "local-transport-preview"
MODES = (PREVIEW, POLICY, TRANSPORT)
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
ALWAYS_FALSE = frozenset({
    "host_key_verified", "target_contacted", "dispatch_attempted",
    "changed", "execution_enabled", "approval_granted",
})
BASE_FIELDS = frozenset({
    "schema_version", "request_id", "execution_mode", "operation", "target",
    "requested_constraints", "catalog_sha256", "playbook_sha256",
    "local_validation_passed", "policy_checked", "target_readiness",
    "verification_passed", "status", "exit_code", "reason",
}) | ALWAYS_FALSE
POLICY_FIELDS = frozenset({"policy_valid", "policy_matched", "request_constraints_match"})
CONTEXT_FIELDS = ("operation", "target", "requested_constraints",
                  "catalog_sha256", "playbook_sha256")

# Each reason has one admissible state. Explicit identities, not truthiness,
# matter: JSON true, 1, false, 0 and null are distinct contract values.
# mode, status, exit, local validated, policy checked, valid, matched,
# constraints matched, transport prepared.
STATES = {
    "invalid_request": (MODES, "denied", 3, False, False, None, None, None, None),
    "local_prerequisite_rejected": (MODES, "denied", 3, False, False, None, None, None, None),
    "local_io_error": (MODES, "error", 5, False, False, None, None, None, None),
    "policy_check_required": ((PREVIEW,), "denied", 3, False, False, None, None, None, None),
    "local_validation_only": ((PREVIEW,), "planned", 0, True, False, None, None, None, None),
    "controller_identity_rejected": ((POLICY, TRANSPORT), "denied", 3, True, False, None, None, None, None),
    "controller_policy_rejected": ((POLICY, TRANSPORT), "denied", 3, True, False, None, None, None, None),
    "controller_policy_unavailable": ((POLICY, TRANSPORT), "error", 5, True, False, None, None, None, None),
    "no_current_matching_grant": ((POLICY, TRANSPORT), "denied", 3, True, True, True, False, None, None),
    "request_constraints_mismatch": ((POLICY, TRANSPORT), "denied", 3, True, True, True, True, False, None),
    "local_transport_rejected": ((TRANSPORT,), "denied", 3, True, True, True, True, None, False),
    "local_transport_unavailable": ((TRANSPORT,), "error", 5, True, True, True, True, None, False),
    "local_context_changed": ((POLICY, TRANSPORT), "denied", 3, True, True, True, False, None, None),
    "local_policy_eligibility_only": ((POLICY,), "planned", 0, True, True, True, True, True, None),
    "local_transport_preparation_only": ((TRANSPORT,), "planned", 0, True, True, True, True, True, True),
}


class ResultError(ValueError):
    """Malformed/inconsistent local result; never include private input."""


def need(condition):
    if not condition:
        raise ResultError("invalid_local_result")


def constraints_valid(value):
    return (
        isinstance(value, dict)
        and set(value) == {"mount", "trigger_max_available_bytes", "required_min_available_bytes"}
        and value["mount"] == "/"
        and maintenance_policy.integer(value["trigger_max_available_bytes"], 0, MAX_UINT64)
        and maintenance_policy.integer(value["required_min_available_bytes"], 1, MAX_UINT64)
        and value["trigger_max_available_bytes"] < value["required_min_available_bytes"]
    )


def validate(result, *, expected_exit_code, expected_mode):
    """Validate a parsed envelope against caller-observed mode and exit.

    Callers must supply the actual process exit status, not a value
    copied from an untrusted message. Local shape checks never prove
    producer identity, currency or authority.
    """
    need(isinstance(result, dict))
    need(type(expected_exit_code) is int and expected_exit_code in (0, 3, 5))
    need(isinstance(expected_mode, str) and expected_mode in MODES)
    mode = result.get("execution_mode")
    need(isinstance(mode, str) and mode == expected_mode)
    fields = BASE_FIELDS
    if mode != PREVIEW:
        fields |= POLICY_FIELDS
    if mode == TRANSPORT:
        fields |= {"transport_prepared"}
    need(set(result) == fields)
    need(type(result["schema_version"]) is int and result["schema_version"] == 1)
    identity = result["request_id"]
    need(isinstance(identity, str) and len(identity) == 36)
    try:
        parsed = uuid.UUID(identity)
    except (ValueError, AttributeError) as exc:
        raise ResultError("invalid_local_result") from exc
    need(parsed.version == 4 and str(parsed) == identity)
    need(all(result[key] is False for key in ALWAYS_FALSE))
    need(result["verification_passed"] is None and result["target_readiness"] == "not_checked")
    reason = result["reason"]
    need(isinstance(reason, str) and reason in STATES)
    modes, status, code, local, checked, valid, matched, limits, prepared = STATES[reason]
    need(mode in modes and result["status"] == status
         and type(result["exit_code"]) is int
         and result["exit_code"] == code == expected_exit_code)
    need(result["local_validation_passed"] is local and result["policy_checked"] is checked)
    if mode != PREVIEW:
        need(result["policy_valid"] is valid and result["policy_matched"] is matched
             and result["request_constraints_match"] is limits)
    if mode == TRANSPORT:
        need(result["transport_prepared"] is prepared)
    if local:
        need(result["operation"] == OPERATION and constraints_valid(result["requested_constraints"]))
        try:
            inventory.valid_name(result["target"])
        except inventory.InventoryError as exc:
            raise ResultError("invalid_local_result") from exc
        for key in ("catalog_sha256", "playbook_sha256"):
            need(isinstance(result[key], str) and DIGEST.fullmatch(result[key]) is not None)
    else:
        need(all(result[key] is None for key in CONTEXT_FIELDS))
    return result


def decode(raw, *, expected_exit_code, expected_mode):
    """Decode bounded UTF-8 bytes with exact keys and no duplicate fields."""
    need(isinstance(raw, bytes) and 0 < len(raw) <= MAX_RESULT_BYTES)
    try:
        result = json.loads(raw.decode("utf-8"), object_pairs_hook=inventory.unique_json)
    except (ValueError, UnicodeError, RecursionError, inventory.InventoryError) as exc:
        raise ResultError("invalid_local_result") from exc
    return validate(result, expected_exit_code=expected_exit_code, expected_mode=expected_mode)
