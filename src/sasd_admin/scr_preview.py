"""SCR H05 local preview, version 1 (FR-01/03/04/18).

Validate an explicit request against the local inventory and reviewed
source-root catalog; optionally evaluate the fixed controller policy.
No target contact, native dispatch or authorization. Requested thresholds
are not effective target policy constraints.
"""
import argparse
import configparser
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import uuid

from . import inventory, maintenance_policy, playbook_catalog, remote, scr_transport_preview, scr_result
from .apt_preflight import ID as OPERATION

MAX_REQUEST_BYTES = 8192
MAX_UINT64 = 2**64 - 1


class RequestError(ValueError):
    """Malformed or unsupported local request; no raw request in errors."""


def require(condition):
    if not condition:
        raise RequestError("invalid_request")


@dataclass(frozen=True)
class Request:
    target: str
    trigger_max_available_bytes: int
    required_min_available_bytes: int

    def requested_constraints(self):
        return {
            "mount": "/",
            "trigger_max_available_bytes": self.trigger_max_available_bytes,
            "required_min_available_bytes": self.required_min_available_bytes,
        }


def parse_request(raw):
    """Strict, bounded, single-operation JSON contract; no I/O."""
    require(isinstance(raw, bytes) and 0 < len(raw) <= MAX_REQUEST_BYTES)
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=inventory.unique_json)
    except (ValueError, UnicodeError, RecursionError, inventory.InventoryError) as exc:
        raise RequestError("invalid_request") from exc
    require(isinstance(data, dict) and set(data) == {
        "schema_version", "operation", "target", "parameters",
    })
    require(type(data["schema_version"]) is int and data["schema_version"] == 1)
    require(isinstance(data["operation"], str) and data["operation"] == OPERATION)
    try:
        target = inventory.valid_name(data["target"])
    except inventory.InventoryError as exc:
        raise RequestError("invalid_request") from exc
    params = data["parameters"]
    require(isinstance(params, dict) and set(params) == {
        "mount", "trigger_max_available_bytes", "required_min_available_bytes",
    } and params["mount"] == "/")
    trigger = params["trigger_max_available_bytes"]
    minimum = params["required_min_available_bytes"]
    require(maintenance_policy.integer(trigger, 0, MAX_UINT64)
            and maintenance_policy.integer(minimum, 1, MAX_UINT64)
            and trigger < minimum)
    return Request(target, trigger, minimum)


def result_template():
    """No positive target, policy, verification or authorization evidence."""
    return {
        "schema_version": 1,
        "request_id": str(uuid.uuid4()),
        "execution_mode": "local-preview",
        "operation": None,
        "target": None,
        "requested_constraints": None,
        "catalog_sha256": None,
        "playbook_sha256": None,
        "local_validation_passed": False,
        "policy_checked": False,
        "host_key_verified": False,
        "target_readiness": "not_checked",
        "target_contacted": False,
        "dispatch_attempted": False,
        "changed": False,
        "execution_enabled": False,
        "approval_granted": False,
        "verification_passed": None,
    }


def local_context(request, source_root, inventory_path):
    """Reuse the inherited readers; return private context, never a grant."""
    root, path = Path(source_root), Path(inventory_path)
    inventory.require(root.is_absolute() and path.is_absolute()
                      and path.suffix in {".yml", ".yaml"},
                      "Explicit absolute source root and inventory file required.")
    catalog, _ = playbook_catalog.load(root)
    row = playbook_catalog.exact(catalog, OPERATION)
    inventory.require(row["kind"] == "maintain"
                      and row["execution_enabled"] is False
                      and row["target_group"] == "sasd_targets",
                      "Unsupported local maintenance contract.")
    target = remote.select_target(path, request.target, required_group="sasd_targets")
    return catalog, row, target


def controller_uid():
    """Only a non-root controller with identical real/effective UID."""
    real, effective = os.getuid(), os.geteuid()
    return real if real == effective and real > 0 else None


def utc_now():
    return datetime.now(timezone.utc)


def policy_result(result, request, context, source_root, inventory_path, prepare_transport=False):
    """Evaluate the fixed administrator policy; never emit private grant data.

    This is snapshot eligibility, not permission to dispatch. Re-read local
    context and policy before returning a positive result, including expiry.
    No authorization is valid across a later call solely because this passed.
    """
    catalog, row, target = context
    uid = controller_uid()
    if uid is None:
        return dict(result, status="denied", exit_code=3,
                    reason="controller_identity_rejected")

    try:
        grants, digest = maintenance_policy.load(catalog)
        evaluated = maintenance_policy.evaluate(grants, digest, target, row, uid, utc_now())
    except (inventory.InventoryError, ValueError, TypeError, RecursionError):
        return dict(result, status="denied", exit_code=3, reason="controller_policy_rejected")
    except OSError:
        return dict(result, status="error", exit_code=5, reason="controller_policy_unavailable")

    # Publish only fixed booleans and fixed reasons; never expose keys,
    # approval references, addresses, users or policy contents/digests.
    result = dict(result, policy_checked=True, policy_valid=True,
                  policy_matched=evaluated["policy_matched"])
    if evaluated["policy_matched"] is not True:
        return dict(result, status="denied", exit_code=3, reason="no_current_matching_grant")

    # Exact request/grant match is deliberately conservative. In particular
    # a higher minimum may require more cleanup, not merely tighter safety.
    # Do not silently substitute either threshold or intersect a request
    # with a grant. Independent target constraints are a separate later gate.
    if evaluated["constraints"] != request.requested_constraints():
        return dict(result, status="denied", exit_code=3,
                    request_constraints_match=False, reason="request_constraints_mismatch")

    if prepare_transport:
        try:
            scr_transport_preview.prepare(target, evaluated)
        except (inventory.InventoryError, remote.RemoteError, ValueError, TypeError,
                KeyError, configparser.Error, RecursionError):
            return dict(result, status="denied", exit_code=3, transport_prepared=False,
                        reason="local_transport_rejected")
        except OSError:
            return dict(result, status="error", exit_code=5, transport_prepared=False,
                        reason="local_transport_unavailable")

    try:
        fresh = local_context(request, source_root, inventory_path)
        fresh_catalog, fresh_row, fresh_target = fresh
        fresh_grants, fresh_digest = maintenance_policy.load(fresh_catalog)
        fresh_uid = controller_uid()
        if fresh != context or fresh_uid != uid or fresh_digest != digest or fresh_grants != grants:
            return dict(result, status="denied", exit_code=3, policy_matched=False,
                        reason="local_context_changed")
        fresh_evaluation = maintenance_policy.evaluate(
            fresh_grants, fresh_digest, fresh_target, fresh_row, fresh_uid, utc_now())
        if fresh_evaluation != evaluated:
            return dict(result, status="denied", exit_code=3, policy_matched=False,
                        reason="local_context_changed")
    except (inventory.InventoryError, remote.RemoteError, ValueError, TypeError, OSError, RecursionError):
        return dict(result, status="denied", exit_code=3, policy_matched=False,
                    reason="local_context_changed")

    if prepare_transport:
        return dict(result, status="planned", exit_code=0, request_constraints_match=True,
                    transport_prepared=True, reason="local_transport_preparation_only")
    return dict(result, status="planned", exit_code=0, request_constraints_match=True,
                reason="local_policy_eligibility_only")


def preview(raw, *, source_root, inventory_path, check_policy=False, prepare_transport=False):
    """Return local validation, optionally local controller-policy eligibility.

    Explicit paths are selected by the local operator, never from the
    request. The catalog hash is snapshot identity, not proof of trust.
    Do not expose resolved addresses, users or raw exceptions.
    """
    result = result_template()
    if prepare_transport and not check_policy:
        return dict(result, status="denied", exit_code=3, reason="policy_check_required")
    if check_policy:
        result.update(execution_mode="local-transport-preview" if prepare_transport else "local-policy-check",
                      policy_valid=None, policy_matched=None, request_constraints_match=None)
        if prepare_transport:
            result["transport_prepared"] = None
    try:
        request = parse_request(raw)
    except RequestError:
        return dict(result, status="denied", exit_code=3, reason="invalid_request")

    try:
        context = local_context(request, source_root, inventory_path)
        catalog, row, _ = context
    except (inventory.InventoryError, remote.RemoteError, ValueError, TypeError, RecursionError):
        return dict(result, status="denied", exit_code=3,
                    reason="local_prerequisite_rejected")
    except OSError:
        return dict(result, status="error", exit_code=5, reason="local_io_error")

    result = dict(result, status="planned", exit_code=0,
                  reason="local_validation_only", operation=OPERATION,
                  target=request.target, requested_constraints=request.requested_constraints(),
                  catalog_sha256=catalog["catalog_sha256"], playbook_sha256=row["sha256"],
                  local_validation_passed=True)
    if check_policy:
        return policy_result(result, request, context, source_root, inventory_path, prepare_transport)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--check-policy", action="store_true",
                        help="Evaluate fixed local controller policy; never dispatch.")
    parser.add_argument("--prepare-transport", action="store_true",
                        help="Inspect temporary pinned transport files locally; requires --check-policy.")
    options = parser.parse_args(argv)
    if options.prepare_transport and not options.check_policy:
        parser.error("--prepare-transport requires --check-policy")
    try:
        raw = sys.stdin.buffer.read(MAX_REQUEST_BYTES + 1)
    except OSError:
        result = dict(result_template(), status="error", exit_code=5, reason="local_io_error")
        if options.check_policy:
            result.update(execution_mode="local-transport-preview" if options.prepare_transport else "local-policy-check",
                          policy_valid=None, policy_matched=None, request_constraints_match=None)
            if options.prepare_transport:
                result["transport_prepared"] = None
    else:
        result = preview(raw, source_root=options.source_root,
                         inventory_path=options.inventory, check_policy=options.check_policy,
                         prepare_transport=options.prepare_transport)
    mode = (scr_result.TRANSPORT if options.prepare_transport else
            scr_result.POLICY if options.check_policy else scr_result.PREVIEW)
    # Refuse to publish a malformed producer result. No synthetic success or
    # raw error/traceback; a consumer rejects exit 7 / missing JSON outright.
    try:
        encoded = json.dumps(result, ensure_ascii=True, sort_keys=True, allow_nan=False)
        scr_result.decode(encoded.encode("utf-8"), expected_exit_code=result["exit_code"],
                          expected_mode=mode)
    except (scr_result.ResultError, KeyError, TypeError, ValueError, RecursionError):
        print("SCR local result contract rejected.", file=sys.stderr)
        return 7
    print(encoded)
    return result["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
