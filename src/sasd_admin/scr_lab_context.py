"""Internal H05 laboratory check preparation, M3.5.1 (FR-04/08).

No dispatch or public CLI. A confirmation is an explicit operator intent
check, not authorization or proof of a disposable VM. Private snapshots
must never be serialized or reused as a permission token.
"""
import configparser
from dataclasses import dataclass, field
from pathlib import Path

from . import inventory, maintenance_policy, remote, scr_preview, scr_transport_preview


class LabContextError(ValueError):
    """Fixed local rejection reason; no private data."""


def need(condition):
    if not condition:
        raise LabContextError("lab_context_rejected")


@dataclass(frozen=True, repr=False)
class _Snapshot:
    # Private, short-lived, in-process state; never expose or persist.
    request: scr_preview.Request
    source_root: Path
    inventory_path: Path
    timeout: int
    context: tuple = field(repr=False)
    uid: int
    grants: list = field(repr=False)
    digest: str = field(repr=False)
    evaluated: dict = field(repr=False)

    def revalidate(self):
        """Check again immediately before each future observation.

        Inherited apt_workflow.check expects InventoryError on policy or
        inventory change. No subprocess, network or policy modification.
        """
        try:
            fresh = _read(self.request, self.source_root, self.inventory_path, self.timeout)
            need(fresh.context == self.context and fresh.uid == self.uid
                 and fresh.grants == self.grants and fresh.digest == self.digest
                 and fresh.evaluated == self.evaluated)
        except LabContextError:
            raise inventory.InventoryError("Laboratory context changed or rejected.") from None


def _read(request, source_root, inventory_path, timeout):
    try:
        uid = scr_preview.controller_uid()
        need(uid is not None)
        context = scr_preview.local_context(request, source_root, inventory_path)
        catalog, row, target = context
        grants, digest = maintenance_policy.load(catalog)
        evaluated = maintenance_policy.evaluate(
            grants, digest, target, row, uid, scr_preview.utc_now())
        need(evaluated["policy_matched"] is True
             and evaluated["constraints"] == request.requested_constraints())
        return _Snapshot(request, source_root, inventory_path, timeout,
                         context, uid, grants, digest, evaluated)
    except (inventory.InventoryError, remote.RemoteError, OSError, ValueError,
            TypeError, KeyError, RecursionError, configparser.Error):
        raise LabContextError("lab_context_rejected") from None


def prepare(raw, *, source_root, inventory_path, confirmed_target,
            confirm_check_only, timeout=120):
    """Prepare a fresh private snapshot for a future approved check-only call.

    No remote provider is called. Exact target confirmation and explicit
    check-only intent precede local policy access; timeout bounds match the
    inherited workflow. No proof of real lab identity or operator authority.
    """
    try:
        request = scr_preview.parse_request(raw)
        need(confirm_check_only is True
             and isinstance(confirmed_target, str)
             and confirmed_target == request.target
             and type(timeout) is int and 1 <= timeout <= 120)
        root, path = Path(source_root), Path(inventory_path)
        need(root.is_absolute() and path.is_absolute())
        snapshot = _read(request, root, path, timeout)
        scr_transport_preview.prepare(snapshot.context[2], snapshot.evaluated)
        snapshot.revalidate()
        return snapshot
    except (inventory.InventoryError, remote.RemoteError, OSError, ValueError,
            TypeError, KeyError, RecursionError):
        raise LabContextError("lab_context_rejected") from None
