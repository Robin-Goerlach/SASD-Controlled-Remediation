# SCR software architecture

Status: target architecture and inherited baseline map; not an implemented
SCR runtime. The normative requirements are in [REQUIREMENTS.md](REQUIREMENTS.md).
The [extraction plan](EXTRACTION-PLAN.md) governs import; [SECURITY.md](../SECURITY.md)
defines the threat boundaries. Architecture proposals may be revised after
the dependency analysis, but must not weaken inherited release gates.

## 1. System context and responsibilities

SCR turns a request for a known corrective action into an explicitly
constrained, observed and accounted attempt. It does not choose which
faults deserve action, maintain inventory, provision servers or replace
Ansible or monitoring. A human or an external caller chooses the request;
independent administrative authority constrains it. The OS remains the
authority on native operation semantics.

```mermaid
flowchart LR
    MON[Monitoring or operator] --> REQ[Typed request]
    INV[External inventory and diagnostics] --> C
    REQ --> C[Controller]
    CP[Controller policy] --> C
    C --> TR[Authenticated transport]
    TR --> U[Unprivileged observation]
    TR --> H[Fixed delegated helper]
    TP[Target grant and hold] --> H
    H --> S[Target operation coordinator]
    S --> L[Local lock and durable records]
    S --> N[Released native adapter]
    N --> OS[Linux resource]
    OS --> V[Independent verification]
    V --> S
    S --> R[Bounded result]
    U --> R
    R --> C
    C --> MON
```

Arrows are data/control dependencies, not existing remote APIs. Observation
and request are separate from privileged mutation. The source prototype
has check-only delegates and internal rehearsals, not the full native
dispatch path shown in the target design.

| Boundary | Responsibility | Must not do |
| --- | --- | --- |
| Caller | Choose target/operation, supply bounded context | Grant privileges or declare verification success |
| Controller | Resolve target, validate typed request, evaluate current controller constraints, coordinate transport | Substitute its authority for target policy |
| Transport adapter | Pin target identity, execute fixed reviewed operations, bound output and duration | Accept raw shell or silently relax host checking |
| Target policy reader | Verify local identity, current grant/hold and exact action | Write policy or automatically clear hold |
| Coordinator | Own scenario lock, reservation, revalidation and result accounting | Execute unregistered commands or silently retry |
| Native adapter | Implement one provider-specific operation under its reviewed native concurrency boundary | Broaden scope or alter unrelated configuration |
| Verifier | Measure independent state/function and protected-resource conditions | Treat a command exit code or caller report as proof |
| Administrative operator | Approve policy, deployment, holds, recovery and release | Delegate authority to untrusted request fields |

## 2. Logical components and dependency direction

A modular monolith with small separately packaged target helpers is the
initial design. No microservices, message broker, central database or
distributed coordinator is required. Names below are logical components,
not committed package paths.

| Component | Principal contracts | Inherited search roots |
| --- | --- | --- |
| Domain and validation | Operation profile, typed constraints, outcome, invariant errors | service_model, maintenance_policy, apt_preflight |
| Controller and external ports | Inventory adapter, request validation, policy and transport | playbookctl, remote, host_pin, inventory, playbook_catalog |
| Trust primitives | Bounded parsing, trusted directory/file access, local account and clock evidence | apt_target, service_target |
| Target coordination | Scenario lock, durable reservation, outcome accounting | one_shot_ledger, service_operation, service_target, log_reopen_attempt, rpm_cache_attempt |
| Provider/scenario logic | Eligibility, selected native configuration and scope, strategy | apt_*, scratch_*, service_*, log_reopen*, rpm_cache_* |
| Verification | Independent measurements, instance identity, protected-resource comparisons | apt_postcheck, service_endpoint, service_postcheck, service_operation_postcheck, log_reopen_postcheck, rpm_cache_postcheck, verifyctl |
| Packaging | Deterministic check-only artifacts and exact installed command contract | *_bundle, *_helper, *_privileged |
| Lab | Synthetic fixtures and private acceptance evidence | lab/, examples/, tests/, scenario documentation |

These are search roots, not a transfer manifest. A module may combine
roles; do not immediately split or rename it. Pure decision logic should
depend on typed evidence rather than OS commands. Controller orchestration
uses explicit adapters. The target helper dependency closure must exclude
controller scheduling, monitoring and arbitrary external callbacks.
Low-level shared trust and clock primitives must not import high-level
scenario orchestration. Changes to package structure follow import parity,
not precede it.

### Deployment views

- Development: unprivileged checkout, temporary fixtures, synthetic
  observations and test seams. Nothing runs against production.
- Check-only lab: installed controller, independently approved disposable
  target, authenticated transport, separately reviewed check-only helper
  and administrator-owned policy. No native mutation permission.
- Future accepted operation: a specific released adapter and target
  artifact, exact privilege rule, approved resource profile and
  independent verification. Other scenarios remain blocked.

A controller may run on a separate system; no persistent agent is
required by the initial design. Local or SSH alternatives to Ansible
are future design choices, not current support promises.

## 3. Requests, evidence and authority

The future operation registry should declare an immutable operation
identity and profile version, supported provider/version/layout,
allowed parameter types and ranges, fixed adapter identity, privilege
mode, affected/protected resources, limits and release state. No dynamic
command construction from alerts, arbitrary plugin selection or
user-supplied executable. Registry data itself is trusted code/configuration,
not a replacement for target authorization.

A request identifies one target, one operation/profile, requested
constraints and a correlation ID. It may refer to a reviewed grant but
cannot supply its own approval, trusted observation or completion
record. No public external execution interface is finalized.

A target identity binds exact inventory identity, resolved address/port,
SSH account and independently verified host key for the inherited SSH
transport; target caller identity is verified separately. Recheck
identity and controller grant before each probe/dispatch and afterwards
where the scenario requires it. Do not equate transport start with
confirmed contact.

Evidence records need scope, observation time, collector/profile version
and freshness conditions. Privileged file paths, raw process/socket
identities, policy references and raw native data remain private unless
an explicit contract permits a minimal redacted value. A digest of
observed bytes identifies data but does not certify trust or authenticity.

### Policy intersection

The effective decision is the intersection of release eligibility,
controller authorization, target authorization, administrative intent,
current evidence, resource identity and coordination state. It is not
the union of permissions. Where inherited space thresholds are combined,
the trigger maximum is the stricter (minimum) of the allowed values and
the required minimum is the stricter (maximum). This is a scenario-specific
rule, not a generic merging algorithm. Inconsistent bounds block.

The controller cannot create its own target grants. Target files must be
trusted, bounded and parsed strictly. Administrative holds and deliberate
stop disposition take precedence over a requested service start.
No automatic hold writer, release-on-expiry or implicit permission
from systemd enablement. Review references are identifiers, not bearer
tokens. Grant validity is checked against UTC wall time; monotonic and
boot-relative time support duration and attempt identity, not authorization
in place of wall-clock validity.

## 4. Lifecycle and state machine

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Observed: exact target and bounded probes
    Observed --> NoAction: condition not needed
    Observed --> Blocked: unsupported or failed prerequisite
    Observed --> Candidate: selected readiness
    Candidate --> Blocked: no current release or authority
    Candidate --> Locked: approved profile and lock
    Locked --> Blocked: stale evidence or spent budget
    Locked --> Reserved: durable attempt record
    Reserved --> NotDispatched: failed final revalidation
    Reserved --> Dispatch: reviewed native path released
    Dispatch --> Observing: independent postcheck
    Dispatch --> Unknown: interrupted or uncertain
    Observing --> SelectedObserved: selected conditions satisfied
    Observing --> Unknown: incomplete or contradictory evidence
    Observing --> ConditionNotMet: functional or resource condition unmet
    NotDispatched --> Accounted
    Unknown --> Accounted
    SelectedObserved --> Accounted
    ConditionNotMet --> Accounted
```

This is a conceptual future state machine. Historical classifiers have
different names and are not changed by this diagram. Today all native
mutation gates remain closed. The actual order of baseline capture and
reservation differs by scenario: capture the independent initial state,
reserve durably before any action, and refresh/cross-check the attempt-bound
baseline as required. A failed reservation can leave a partial record;
it must not be interpreted as no attempt. A failed completion may leave
an uncertain reservation, even when a result cannot be returned.

### Failure semantics and result contract

Treat transport, execution and verification as distinct:
- locally planned, target not contacted, observation completed;
- authorized candidate versus actual released action;
- action not dispatched, possibly dispatched, reported completed;
- condition observed, not met or unknown;
- accounting completed or uncertain.

An external result must not establish a local reservation or permit
dispatch. Strictly decode required fields and types, duplicate keys,
size, operation/target binding and consistency. Ignore no unexpected
security-sensitive fields; reject unsupported schema versions. Unknown
is a first-class outcome. A positive measured postcondition must not
convert a missing action report into a verified repair.

For M1/M2 preserve the upstream schemas and exit meanings. For a future
SCR public envelope (design pending) document schema version, request
identity, operation/profile, safe target reference, timestamps/duration,
decision, mutation/dispatch evidence, verification state, blockers and
accounting state. Use explicit tri-state values where absence of evidence
differs from false; never fake a result after a crash. Do not expose
private attempt tokens. Process exit status and structured report must
agree, but neither establishes host health.

## 5. Coordination, persistence and clocks

The existing scenarios have different lock and accounting domains:

| Domain | Source model | Limitation |
| --- | --- | --- |
| APT | Selected native lock checks and internal cleanup candidate | Check lock lifetime is not a future apply reservation |
| Scratch | Dedicated workspace cooperative producer lock | Non-cooperating writers and external cleanup must be excluded |
| H14 legacy | Per-unit ledger and cooldown, existing service-recovery flock | Does not consume new hold/reservation rules |
| Common service | Same H14 flock; new shared one-shot reservation/completion | Both future start paths must use it; nonempty legacy history blocks |
| H15 | Separate fixed log-reopen directory and one-shot ledger | Does not coordinate native systemd or other domains |
| RPM | Shared DNF/Zypper one-shot ledger | Selected lock markers are not acquired native locks |

Do not merge these into one generic global lock or add distributed
coordination during import. Document the lock acquisition order and
native operation lifetime before enabling any new combined operation.
A lock protects only cooperating actors sharing the same inode/state
boundary. External package managers, systemd and administrators must
be handled through reviewed native and operational protocols.

Inherited one-shot records are created exclusively, with trusted
directory/file identity checks, file and directory fsync, separate
completion and no automatic refund. Preserve partial records. Keep
original paths and schemas during import; future state migration needs
an explicit compatibility and recovery decision. No cleanup of historical
records or schema reset in an installer. A missing required directory or
lock is not an implicit authorization to create it as root.

Use wall-clock UTC for grant windows, monotonic clocks for deadlines,
boot ID and boot-relative clocks where inherited accounting requires them.
Check backwards clocks, boot transitions, namespace equivalence where
needed, maximum evidence age and identity changes. Deadlines are
cooperative unless an accepted outer mechanism proves stronger bounds;
do not claim hard preemption of kernel I/O.

## 6. Scenario-specific profiles and verification

Preserve the exact source documentation and fixture contracts. The
following is an architecture summary; the release-gate register in
ROADMAP.md and the imported source documents are more specific.

| Scenario | Key scope constraint | Independent evidence |
| --- | --- | --- |
| H05 APT | Download archive only; not package removal or metadata cleanup | Available root bytes, cleanup report, scope and protected state |
| H06 scratch | Explicitly disposable cooperating workspace only | Independent filesystem baseline and eligible discarded entries; unrelated files preserved |
| H14 failed service | Exact synthetic sasd-recovery-lab.service, no general restart | New invocation, selected listener and fixed HTTP condition |
| H15 log reopen | Exact synthetic log/fixture; no real log deletion | Old selected references absent, linked replacement, synthetic payload and free-space evidence |
| RPM DNF/Zypper | Selected package cache scope; native effective settings and locks still open | Package subset/allocation, protected metadata, same filesystem and threshold |
| Inactive service | Explicit running intent, clear hold, clean inactive candidate | Shared service baseline and postcheck; no boot configuration changes |

The common service postcheck inherits a 30-second baseline budget,
120-second age limit, 120-second observation budget, three rounds and
five-second minimum intervals. It checks same new invocation and selected
loopback listener before and after the fixed HTTP request. This is
selected functional evidence, not exclusive ownership, continuous
availability or causal attribution. H15 and RPM use different bounded
two-round profiles; do not normalize their parameters without review.
The source is authoritative for exact limits and provider-specific
decisions. General resource/dependency health is still unproven.

## 7. Security, packaging and operations

Threat model and reporting guidance: [SECURITY.md](../SECURITY.md).
Build controller wheels and standalone helper artifacts in unprivileged
isolated environments. Reproduce historical bundle bytes and verify
included files, mode, version, interpreter isolation and path. Changing
namespace/package initialization can change a helper digest or relative
imports. Keep deployed helper identity distinct from controller version.
A source artifact is not automatically suitable for privileged installation.

Use synthetic deny-by-default examples; keep real policy, host inventory,
target records and logs private. Future installation documentation must
specify prerequisites, ownership/permissions, upgrade/uninstall,
version compatibility and rollback. Uninstall must not discard evidence
or reset spent budgets. No automatic provisioning during import.

Default testing includes static imports, pure decisions, transport
decoder rejection, temporary state/filesystem tests, artifact build and
installation in a venv. Native acceptance requires explicit lab identity
and approved scope. No production targets from CI; no CI secrets for
target access. See [REQUIREMENTS.md](REQUIREMENTS.md) and
[ROADMAP.md](ROADMAP.md) for traceability and gates.

## 8. Proposed physical structure and deferred decisions

The first import should retain source module paths as far as necessary
for parity. A possible long-term shape is:

```text
src/                 controller, contracts, provider logic
                     and separately buildable target helper sources
tests/               unit, fixture, compatibility and negative cases
lab/                 synthetic fixtures and acceptance templates
docs/                architecture, requirements, provenance and gates
examples/            inert, explicitly non-authorizing examples
.github/workflows/   isolated CI
```

No directories or packages above are implied to exist yet. Final naming
of package/CLI, API/schema versioning, dependency ownership, lifecycle of
attempt state, hold-update protocol, global/native concurrency, release
artifact integrity and operator recovery remain open decisions. Track
them in the roadmap handoff and review them before the milestone that
depends on them. Prefer a small working Bookworm workflow over expanding
the architecture speculatively.

## 9. Source anchors

Pinned upstream [development status](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/DEVELOPMENT-STATUS.md),
[service operation boundary](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-BOUNDARY.md),
[service postcheck](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-POSTCHECK.md)
and [RPM gate](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/RPM-CACHE-RELEASE-GATE.md).
Other scenario-specific documents are listed in the extraction plan.
