# SCR requirements specification

Status: initial engineering baseline for review. These requirements
describe the intended product and mandatory extraction constraints.
They do not certify the current implementation or authorize execution.
The original source release gates remain binding. Requirement IDs
are stable; refine by recorded revision rather than silently changing
their meaning.

## 1. Stakeholders and scope

Primary users: Linux administrators and infrastructure engineers who
need repeatable, limited recovery operations; secondary users: external
monitoring/automation callers consuming a documented result. Maintainers
need reproducible code, tests, provenance and clear release boundaries.
Administrators retain authority over desired state, privilege, holds and
recovery. Operators need useful outcomes even when no action is safe.

SCR owns controlled remediation, not inventory CRUD, general diagnostics,
Ansible playbook libraries, monitoring, event scheduling or server
provisioning. The initial product targets one system per request.
The minimum useful deliverable is an accepted read-only end-to-end
Bookworm workflow followed by exactly one accepted mutation profile
on a disposable VM. Production release is separate.

Priority notation: MUST = release or import gate at the stated milestone;
SHOULD = preferred target, deviation documented; LATER = explicitly
outside the initial milestone. Verification evidence must be recorded,
not inferred from a requirement's presence.

## 2. Functional requirements

| ID | Priority / milestone | Requirement | Acceptance evidence |
| --- | --- | --- | --- |
| FR-01 | MUST M3 | Accept exactly one registered operation and explicit target per request; reject unsupported IDs, ambiguous targets and arbitrary commands. | Valid request; unknown ID, multiple hosts, injected arguments rejected before dispatch. |
| FR-02 | MUST M3 | Resolve target and bind the chosen transport to independently verified identity; preserve current SSH pin semantics where inherited. | Correct key succeeds in lab; wrong, missing, changed or ordinarily trusted but unpinned key blocks. |
| FR-03 | MUST M3 | Validate typed operation parameters, required fields, bounds and schema version before any native call. | Missing/extra/duplicate keys, wrong type including bool-as-int, oversized inputs rejected. |
| FR-04 | MUST M3 | Support explicitly requested bounded observation with no corrective action. Separate preview, observation and target contact evidence. | Preview invokes no transport; check-only path has documented side effects and no apply. |
| FR-05 | MUST M3 | Evaluate current trusted controller policy against exact identity, operation, parameters and validity window. | Expiry, wrong account/host/operation, changed policy/inventory block progression. |
| FR-06 | MUST M3 | Enforce independent target policy and delegated local identity; intersect constraints rather than broaden them. | Wrong target grant/account/UID, invalid file, mismatched thresholds and tampered report denied. |
| FR-07 | MUST M4/M5 service | Respect explicit runtime intent, previous stop disposition and administrative holds for applicable service paths. | Running/stopped/on-demand, non-clear/expired/missing/unmatched clear, revocation after reservation tested; H14 cannot bypass common boundary. |
| FR-08 | MUST M3 | Evaluate supported OS, provider, configuration and resource profile before positive eligibility; unknown combinations block. | Wrong provider/version/layout, missing prerequisite, changed config and unsupported feature negative tests. |
| FR-09 | MUST M4 | Coordinate operations using reviewed scenario and native lock lifetimes. No interpretation of absent lock hints as acquired exclusive access. | Actual native competing actor tests and cooperative lock contention on disposable VM; documented lock order. |
| FR-10 | MUST M4 | Capture fresh independent baseline and bind it to target, resource, profile and attempt where applicable. | Stale, wrong boot/namespace/identity or changed candidate rejected; no dispatch. |
| FR-11 | MUST M4 | Reserve a durable attempt before mutation; preserve uncertain partial writes and enforce spent budget. | Concurrent reserve, existing/malformed record, disk-full/fsync failure, reboot and strategy switch cannot permit second dispatch. |
| FR-12 | MUST M4 | Revalidate relevant authorization, lock, identity, release state and evidence immediately before dispatch, and as needed throughout. | Revocation or candidate change after reserve blocks dispatch; attempt retained. |
| FR-13 | MUST M4 | Execute only an explicitly reviewed, released, least-privilege native operation within its resource and time boundary. | Exact artifact/argument and scope acceptance; wrong argument, broader sudo and unsupported provider denied; no fallback. |
| FR-14 | MUST M4 | Independently assess scenario-specific functional/resource postconditions and protected resource state. | No positive result with missing baseline, changed identity, failed function, incomplete rounds or protected-state violation. |
| FR-15 | MUST M4 | Distinguish not dispatched, possibly dispatched, condition not met, selected observation and unknown. Never convert missing action evidence into verified repair. | Inject transport loss, missing completion, parse error, positive measurement after unknown dispatch; preserve uncertainty. |
| FR-16 | MUST M4 | Record outcome bound to exact reservation and accepted clock/boot semantics; accounting failure never refunds. | Wrong token/scenario/boot or backward clock rejected; post-revocation unknown accounting supported where applicable. |
| FR-17 | MUST M4 | Provide documented manual escalation and recovery for blocked/uncertain operations. No automatic retries or state reset. | Interrupted test leaves recoverable private evidence and operator instructions; no second dispatch. |
| FR-18 | MUST M3 | Return bounded versioned structured evidence with documented status and exit behavior; distinguish observed from verified. | Strict decoder tests for unsupported schema, inconsistent status/exit, invalid flags and missing output. |
| FR-19 | SHOULD M5 | Establish stable shared policy/evidence/operation/result contracts after parity, not a rewrite during import. | Compatibility tests and recorded interface decisions; no general engine introduced without use case. |
| FR-20 | SHOULD M7 | Provide explicit adapter for external callers without granting additional authority or requiring SCR for direct playbooks. | External request cannot override target grants or gates; original toolbox remains independently installable. |

No FR grants permission to run a real operation. For M4 only the chosen
profile's applicable requirements need implementation/acceptance; all
other profiles remain explicitly blocked. Common service integration is
required before a service mutation, even if the M4 candidate is H14.

## 3. Security and nonfunctional requirements

| ID | Priority / milestone | Requirement | Acceptance evidence |
| --- | --- | --- | --- |
| SEC-01 | MUST all | Fail closed on missing, stale, inconsistent, unsupported or untrusted evidence. Never allow user-supplied approval booleans. | Negative test for each trust boundary; absence of evidence cannot become positive approval. |
| SEC-02 | MUST M2/M3 | Preserve native deny-only gates, no public simulation callback, no arbitrary command/path or generic privileged interpreter. | Inspect registry, CLI, bundle and helper arguments; unsupported apply fails. |
| SEC-03 | MUST M3 | Exact administrator-owned target artifacts, trusted path/file identity, root-only policy/state where specified, verified account and isolated execution. | Wrong permissions, symlink, hardlink, altered digest, environment and caller cases; actual lab ownership review. |
| SEC-04 | MUST M4 | Protect logs/evidence, user data, backups, database and recovery material, integrity baselines and unrelated resources. | Profile-specific before/after evidence and retention/recovery disposition; no broad deletion. |
| SEC-05 | MUST all | No secret, private inventory or live diagnostic evidence in Git, public reports or CI. | Content/history review, synthetic fixtures, sanitized errors and output tests. |
| SEC-06 | MUST M4 | Explicitly account for native concurrency, races, external administrators and OS trust limitations. | Threat review, before/after identity checks, native actor tests; no overclaim of exclusivity. |
| SEC-07 | MUST M2/M3 | Reproduce and inspect helper artifacts, preserve frozen source inputs and version identity, verify expected digest. | Repeated independent builds, byte comparisons, mismatched artifact rejection; differences separately approved. |
| NFR-01 | MUST M3 | Bound subprocess time, output, parsing, traversal and evidence age per profile; document kernel/remote timeout limits. | Oversized, timeout, too-deep, stale and malformed cases; actual limits recorded. |
| NFR-02 | SHOULD M3 | Minimize resource and dependency cost; no mandatory persistent services, database or broker. | Dependency inventory and measured baseline on reference VM; no invented performance target. |
| NFR-03 | MUST M2 | Preserve behavior and provenance of selected imported code before architectural changes. | Manifest hashes, relevant upstream test comparison, documented deviations and independent CI. |
| NFR-04 | MUST M3 | Install/uninstall controller in isolated environment and document supported Python/provider versions and exact required tools. | Clean venv install/uninstall and entry point tests; unsupported versions reported, not silently accepted. |
| NFR-05 | MUST M4 | Explicit release profile per distribution/provider/layout/architecture. Native semantics must be observed before release. | Disposable VM results with exact versions and accepted residual risks. |
| NFR-06 | MUST M2+ | Maintain modular architecture, clear contracts, focused comments and reproducible tests; no unexplained dependencies or duplicate canonical code. | Review import graph, test coverage of invariants and recorded decisions. |
| NFR-07 | MUST M4 | Durable accounting with conservative crash semantics; storage and snapshot limitations documented. | Fault injection and disposable VM interruption/power-loss tests; partial state blocks. |
| NFR-08 | MUST M3 | Documentation of installation, prerequisites, privilege, side effects, failure codes and recovery appropriate to actual released capability. | Another operator can reproduce approved check-only workflow; no unstated prerequisite. |
| NFR-09 | MUST all | Distinguish implementation, CI, target acceptance and release. | Status/report includes exact ref, environment, executed/skipped tests, outstanding gates. |
| NFR-10 | SHOULD M6 | Resource-conscious operation on supported ARM/Pi systems and older Linux hosts. | Measured CPU/RAM/time/I/O and provider limitations on actual hardware; profile unsupported until evidence. |

The upstream controller specifies Python >=3.9 and PyYAML >=6,<7;
upstream CI uses Python 3.12 and ansible-core >=2.19,<2.22. These are
source facts, not final SCR dependency requirements. M1 must determine
the necessary closure and M2/M3 verify the actual compatible version
matrix. Target helpers may have different interpreter prerequisites.

## 4. Scenario requirements and scope exclusions

| ID | Scenario | Required selected behavior | Must not infer or do |
| --- | --- | --- | --- |
| SC-05 | H05 APT | Exact archive scope, independent available-byte baseline, actual native lock and postcheck, offline recovery review | Delete installed packages, package DB, arbitrary cache or metadata |
| SC-06 | H06 scratch | Cooperating producer contract and designated disposable workspace, reject active/foreign/unsafe entries, independent measurement | General /tmp or /var/tmp cleanup; close active handles or use age alone |
| SC-14 | H14 failed service | Exact synthetic failed-service profile, independent grants, common hold/attempt boundary, effective manager/graph review and new instance/function evidence | Generic restart, enable/disable, start dependencies to make checks pass |
| SC-15 | H15 log reopen | Explicit synthetic fixture and old reference disposition, reviewed reopen mechanism, replacement and selected holder observations | Delete real logs, arbitrary signal dispatcher, guarantee all references or causal space recovery |
| SC-RD | DNF package cache | Exact DNF version/effective root and repository settings, retention/native lock, package-only scope, protected metadata and resource condition | Treat marker absence as lock or include metadata/database cleanup |
| SC-RZ | Zypper package cache | Actual libzypp configuration precedence, retention/native lock, package-only scope and accepted layout | Assume static parser proves effective config; change Btrfs or RPM DB aliases to pass |
| SC-SA | Inactive service | Explicit running intent and reviewed restart disposition, valid clear hold, exact inactive state and reviewed dependencies/conditions; common service postcheck | Start a deliberately stopped or on-demand service; modify boot configuration |

All scenario requirements are conditional on selection and separate
release. Exact inherited H identifiers are preserved; no new H numbers
invented. Other scenarios, generic APIs, scheduling, fleet mutation,
storage repair, firewall changes, generic log cleanup, arbitrary process
termination, automatic security isolation and AI-directed decisions are
out of scope for the initial product.

## 5. Data and interface constraints

The eventual request, result and local state schemas must specify
version, required/optional fields, type and units, constraints, clock
source, compatibility, privacy and failure behavior. Keep the existing
source schemas during import. Do not assign new public status meanings
before interface review. Document whether changed=false means no
mutation intended or observed; do not equate it with no side effects.
Private attempt identifiers and policy references are not public
authorization tokens.

A result must preserve native return codes separately from interpreted
status where applicable. Selected conditions, verified outcome, repair
attribution, dispatch state and approval are distinct. No positive
verification flag from incomplete evidence. Missing output is an unknown
outcome, not a successful no-op. Persist only the minimum state needed
for accounting; local retention and controlled reset are future design
decisions, not automatic features.

## 6. Acceptance record and traceability

For each requirement or scenario, record:
- ID, test ID, exact commit and artifact digests, environment, prerequisites;
- expected result and actual result including negative cases;
- level (unit/fixture, CI, disposable target, release review);
- pass/fail/not run/not applicable and justification;
- sanitized evidence reference, reviewer, date, limitations and residual risk.

Use the work package IDs in [ROADMAP.md](ROADMAP.md) to link requirements,
implementation and tests. A passing test does not close a requirement
outside its evidence level. No native release while an applicable MUST
is open. Documentation-only requirements may be reviewed without executing
code. Keep real lab evidence outside the public repository.

## 7. Explicit open decisions

M1: actual import set, mixed-module ownership, third-party notices,
compatibility and license review. M2: package name/version, minimal
dependency closure, artifact identity and test parity. M3: exact public
check-only contract and supported controller/target versions. M4: choose
one candidate, native concurrency and deadline enforcement, trusted
packaging, operator disposition and release procedure. M5: common
service coordination and hold-update protocol, state lifecycle,
versioned shared contracts. M6/M7: further platform profiles and
external adapters. No decision is assumed resolved merely because
it is described in the architecture.
