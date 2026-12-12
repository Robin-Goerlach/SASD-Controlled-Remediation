"""Internal H05 offline evidence inspection (FR-06/18, SEC-01/03).

Reuse the existing strict delegated-report and df decoders. Untrusted
strings are not authenticated transport evidence, even if internally
consistent. Never expose this as a dispatch or authorization interface.
"""
from . import apt_privileged, inventory, maintenance_policy, remote, verifyctl

MAX_REPORT_BYTES = 16384
MAX_BASELINE_BYTES = 524288
MAX_UINT64 = 2**64 - 1


def bounded_text(value, limit):
    """Bound allocation before encoding and reject invalid Unicode."""
    return isinstance(value, str) and 0 < len(value) <= limit and len(value.encode("utf-8")) <= limit


def valid_context(account, constraints):
    """Expected account and limits come from a separately validated context."""
    return (
        isinstance(account, str) and account != "root"
        and inventory.USER_RE.fullmatch(account) is not None
        and isinstance(constraints, dict)
        and set(constraints) == {"mount", "trigger_max_available_bytes", "required_min_available_bytes"}
        and constraints["mount"] == "/"
        and maintenance_policy.integer(constraints["trigger_max_available_bytes"], 0, MAX_UINT64)
        and maintenance_policy.integer(constraints["required_min_available_bytes"], 1, MAX_UINT64)
        and constraints["trigger_max_available_bytes"] < constraints["required_min_available_bytes"]
    )


def inspect(delegated_raw, baseline_raw, *, expected_account, controller_constraints):
    """Inspect two untrusted reports; return only a bounded offline summary.

    The legacy delegated interpreter assumes its caller has already
    authenticated the transport. Its positive trust flags are deliberately
    NOT copied. Even a matching digest or claimed native lock is not proof
    of execution, freshness, target policy authority or peer identity.
    Baseline df data is separately decoded, never a postcondition of apply.
    """
    base = {
        "schema_version": 1,
        "evidence_mode": "offline-h05-inspection",
        "status": "rejected",
        "reason": "invalid_context",
        "report_consistent": False,
        "baseline_valid": None,
        "reported_decision": None,
        "reported_effective_constraints": None,
        "reported_baseline_condition_met": None,
        "reported_baseline_above_trigger": None,
        "target_readiness": "not_checked",
        "host_key_verified": False,
        "target_policy_verified": False,
        "caller_identity_verified": False,
        "privileged_check_completed": False,
        "native_locks_verified": False,
        "target_contacted": False,
        "dispatch_attempted": False,
        "execution_enabled": False,
        "approval_granted": False,
        "apply_enabled": False,
        "changed": False,
        "verification_passed": None,
    }
    if not valid_context(expected_account, controller_constraints):
        return base

    try:
        if not bounded_text(delegated_raw, MAX_REPORT_BYTES):
            return dict(base, reason="delegated_report_rejected")
        outcome = apt_privileged.interpret(
            delegated_raw, {"user": expected_account}, controller_constraints)
    except (remote.RemoteError, inventory.InventoryError, ValueError, TypeError,
            KeyError, RecursionError, OSError):
        # No raw report, exception, account, digest or private paths.
        return dict(base, reason="delegated_report_rejected")

    data = outcome["data"]
    effective = data["effective_constraints"]
    # Preserve the frozen intersection semantics, not arbitrary supplied
    # policy. A higher required minimum is a readiness condition only,
    # never permission to delete more packages.
    summary = dict(base, report_consistent=True,
                   reported_decision=data["decision"],
                   reported_effective_constraints=effective)
    if baseline_raw is None:
        return dict(summary, status="incomplete", reason="baseline_missing")

    try:
        if not bounded_text(baseline_raw, MAX_BASELINE_BYTES):
            return dict(summary, baseline_valid=False, reason="baseline_rejected")
        available = verifyctl.filesystem_bytes(baseline_raw, "/")
    except (remote.RemoteError, inventory.InventoryError, ValueError, TypeError,
            KeyError, RecursionError, OSError):
        return dict(summary, baseline_valid=False, reason="baseline_rejected")

    # Two reports need not describe the same instant; never turn a
    # difference into a new candidate or claim verified remediation.
    return dict(summary, status="consistent", reason="offline_structure_only",
                baseline_valid=True,
                reported_baseline_condition_met=available >= effective["required_min_available_bytes"],
                reported_baseline_above_trigger=available > effective["trigger_max_available_bytes"])
