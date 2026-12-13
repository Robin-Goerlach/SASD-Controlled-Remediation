# SCR development roadmap and handoff register

Status: reviewed experimental development baseline; see [final technical review](DEVELOPMENT-BASELINE-REVIEW.md). The first merge requires green candidate CI; M3 begins after verified merge. All native acceptance gates remain closed. This roadmap is an ordered work plan, not a calendar,
release promise or claim of current implementation. It follows
[README](../README.md), [requirements](REQUIREMENTS.md),
[architecture](ARCHITECTURE.md) and [extraction plan](EXTRACTION-PLAN.md).
Use exact evidence and requirement IDs rather than percentage completion.

## 1. Current state

| Fact | State |
| --- | --- |
| New repository and original MIT license | Present |
| English product README | Present |
| Foundation documents | Prepared at M0; maintainer review pending |
| Upstream source | 0.36.5 at cfbd2274ced3f23b44df0934cb0fc9e0363080d2 |
| Upstream scope decision | aaf377e019269fb50cc4716478d80d42eef205bc |
| Upstream CI | Both source/scope commits 6/6 passed |
| Actual SCR source import, package and independent CI | 230 source files verified; initial CI 2/2 jobs passed |
| Actual target acceptance | Not performed |
| Native mutation and production release | Not available |
| Next actionable work | Verify first merge candidate CI; then M3 local H05 Bookworm check-only contract |

The source contains seven maintenance candidates; no native apply is
released. Source CI is not SCR CI or proof of lab acceptance. Preserve
the source and let ordinary playbook development proceed independently.

## 2. Development discipline

Prioritize a real, small workflow over more simulated scenarios.
Do not add abstract interfaces or providers without a concrete
milestone need. Separate implementation, CI, target acceptance and
release approval. Use status labels: not started, in progress,
implemented-unverified, CI passed, target accepted, release approved,
blocked, deferred. Mark a milestone complete only when all applicable
exit criteria have evidence; a blocker does not silently become done.
A documentation milestone does not require pretending code exists.

The first selected mutation candidate is H05 APT download cache or the
exact H14 synthetic service, not both in parallel. Select after M2
dependency, native semantics, lab and risk review. If the service is
selected, common H14/activation hold and attempt integration is a
prerequisite to any mutation, not optional later cleanup. M5 then
stabilizes shared contracts across further profiles. If no approved
lab is available, M3/M4 remain blocked while safe documentation and
unprivileged regression work can proceed.

## 3. Milestones and work packages

### M0 — Project foundation

| ID | Deliverable | Exit evidence |
| --- | --- | --- |
| M0.1 | Repository, README, MIT license | Exact files and source/license references checked |
| M0.2 | Six foundation documents and linked reading order | Cross-document consistency, explicit scope and open decisions |
| M0.3 | Maintainer review | Scope, roadmap and security process reviewed; decisions recorded |

No source import, package release, native actions or lab setup here.

### M1 — Extraction analysis

| ID | Deliverable | Requirements / exit evidence |
| --- | --- | --- |
| M1.1 | Verify pinned source, tree and license | NFR-03, SEC-05; complete path/mode/hash inventory |
| M1.2 | Static/dynamic imports, ownership and runtime/test graph | NFR-03/06; classify all relevant files/symbols |
| M1.3 | Helper/fixture/catalog contract and historical gate inventory | SEC-02/07; exact bundles, artifact identities and dependencies |
| M1.4 | Actual machine-readable manifest, risk/license review, proposed layout | SEC-05, NFR-03; unresolved blockers and X01–X12 plan |
| M1.5 | Owner review of manifest revision | Explicit accepted scope and dependency closure; no unresolved required import/security issue |

Follow the procedure in EXTRACTION-PLAN.md. All M1 work analysis-only.
Do not import before M1.5 review. Proposed branch:
feature/import-remediation-baseline.

### M2 — Reproducible import

| ID | Deliverable | Requirements / exit evidence |
| --- | --- | --- |
| M2.1 | Selective source snapshot and original notices | NFR-03, SEC-05; approved manifest, provenance and hashes/modes |
| M2.2 | Minimal compatibility adaptations and packaging | NFR-03/04/06; isolated import/install; dependency and entry point inventory |
| M2.3 | Relevant source regression and deterministic artifact checks | SEC-02/07; X02–X08, actual tests/skips and deviations |
| M2.4 | Independent CI and documentation | SEC-05, NFR-09; X09–X12, documented no source changes |
| M2.5 | Review import report and readiness | All applicable X checks passed or explicitly blocked; no weakened gate; owner review before main merge |

Deliver PROVENANCE.md, IMPORT-REPORT.md and actual CI evidence.
Code import does not authorize helper installation. Preserve old CLI
and direct playbook usability; shared temporary dependencies have
recorded ownership and exit plan.

### M3 — Read-only MVP (Bookworm)

| ID | Deliverable | Requirements / exit evidence |
| --- | --- | --- |
| M3.1 | Select first scenario and exact compatibility profile | FR-08, SC-05 or SC-14; actual provider, prerequisites and risk review |
| M3.2 | Versioned read-only request/result and local preview | FR-01/03/04/18; strict inputs, no dispatch from preview |
| M3.3 | Target identity and independent controller/target policy | FR-02/05/06, SEC-01/03; wrong-key/account/policy negative cases |
| M3.4 | Reproducible check-only helper packaging and operator guide | SEC-02/07, NFR-04/08; exact artifact, arguments, permissions and uninstall preservation |
| M3.5 | Approved disposable VM and real check-only workflow | FR-04/08, NFR-01/02/05; actual SSH, delegated privilege and bounded observation, documented side effects |
| M3.6 | Read-only acceptance record | NFR-09; successful and negative real cases, release gates still deny mutation |

No general interpreter sudo or production installation. Confirm
check-only lock or native metadata side effects before lab use.
Do not claim remote operation success merely from local test evidence.
If a candidate is unsuitable, record reasons and choose the other
after review, rather than broadening its permissions.

### M4 — First controlled operation

| ID | Deliverable | Requirements / exit evidence |
| --- | --- | --- |
| M4.1 | Exact operation profile and independent review | FR-07/08/13, SEC-04/06, applicable SC; allowed/protected scope, retention/intent, native side effects |
| M4.2 | Native lock and administrative coordination protocol | FR-09/12, SEC-06; native actor tests, lock order and authority revalidation |
| M4.3 | Durable reserve/dispatch/completion and uncertainty model | FR-10/11/15/16/17, NFR-07; faults, interrupted writes, restart and spent budget evidence |
| M4.4 | Independent postcheck and explicit terminal accounting | FR-14/15/16/18; scope, identity, unmet and unknown cases |
| M4.5 | Reviewed trusted native packaging and outer deadline | FR-13, SEC-02/03/07, NFR-01; exact artifact/entry, approved target permissions, no arbitrary execution |
| M4.6 | Explicitly authorized disposable VM mutation and fault acceptance | Applicable FR/SEC/NFR/SC; expected/observed before/after, negative cases, recovery and no unauthorized side effects |
| M4.7 | Profile-specific release decision | Maintainer reviews evidence, residual risk, install/rollback/upgrade and scope; no blanket production release |

A native adapter design or internal simulation is not an accepted
operation. A mutation requires separately authorized lab scope and
reviewed implementation; do not flip a flag to bypass deny gates.
All other scenarios remain blocked. No automatic production rollout.

### M5 — Common remediation contracts

| ID | Deliverable | Exit evidence |
| --- | --- | --- |
| M5.1 | Stable operation, policy, evidence and result contracts | FR-19; compatibility tests and recorded interface decisions |
| M5.2 | Common service-operation integration and administrative hold protocol | SC-14/SC-SA, FR-07/09/11/12; no legacy fallback, cross-scenario attempts and revocation tests |
| M5.3 | Explicit operator recovery and state evolution design | FR-16/17, NFR-07; review no-refund semantics, state migration, rollback and power-loss behavior |
| M5.4 | Remove temporary dependency duplication by reviewed boundary | NFR-06; canonical owner, no backwards dependency; parity tests |
| M5.5 | Additional profile review | One profile at a time; all applicable M4 gates repeated |

If M4 selects H14, complete the applicable M5.2 subset before
M4.6; M5 does not defer a security prerequisite. No reset mechanism
or general retry policy is authorized by this milestone description.

### M6 — Scenario and platform expansion

| ID | Deliverable | Exit evidence |
| --- | --- | --- |
| M6.1 | Debian 13 regression | Exact provider/interpreter, real check-only and applicable accepted operation tests |
| M6.2 | H06 producer/workspace acceptance | SC-06; actual cooperating producer and exclusion of external cleanup |
| M6.3 | H15 log-reopen acceptance | SC-15; exact fixture, holder/evidence review, native operation and failure acceptance |
| M6.4 | DNF candidate | SC-RD; actual version, effective configuration, native locks, package-only/protected scope |
| M6.5 | Zypper candidate | SC-RZ; actual libzypp, precedence, retention, layout and native locks |
| M6.6 | ARM/Pi and resource constraints | NFR-10; actual supported hardware and measured resource profile |
| M6.7 | Additional real use cases | Evidence of demand, explicit scope and complete M4 gate per profile |

Rocky 8/9/10 and Leap 15.6/16.0 are inherited validation candidates,
not a support promise; review vendor lifecycle before testing/adoption.
Unsupported native combinations remain blocked. Do not modify a
filesystem, disable security or alter production provider configuration
merely to satisfy a narrow lab assumption.

### M7 — External integration

| ID | Deliverable | Exit evidence |
| --- | --- | --- |
| M7.1 | Versioned external request/result adapter | FR-20; no caller authority escalation or raw command |
| M7.2 | Ansible/diagnostic integration compatibility | Old toolbox independent; pinned reviewed interfaces, no duplicate ownership |
| M7.3 | External monitoring demonstration | External scheduling; exact authorized single-target request, uncertainty and manual escalation preserved |
| M7.4 | Documentation and supported profile matrix | Reproducible setup; release and support scope explicit |

No always-on monitoring agent, fleet orchestrator, event router or
scheduler is required. Any expansion beyond these boundaries needs
a new owner-approved scope decision.

## 4. Inherited scenario gate register

All rows are source prototypes imported on the feature branch; no native operation is released.
Preserve the detailed original release-gate documents, acceptance
matrices and frozen artifacts in the reviewed import. The following
register prevents loss of known open work.

| Scenario | Source documentation | Known open gate |
| --- | --- | --- |
| H05 APT | APT-WORKFLOW-ACCEPTANCE, APT-CLEANUP-CANDIDATE | Actual Bookworm SSH/sudo and native locking/scope, trusted packaging and apply integration, independent outcome; offline retention review |
| H06 scratch | SCRATCH-WORKFLOW-ACCEPTANCE, SCRATCH-PRODUCER-API | Actual cooperating producer, external cleanup exclusion, native acceptance, apply integration |
| H14 failed service | SERVICE-RECOVERY-RELEASE-GATE, SERVICE-OPERATION-BOUNDARY | Actual systemd/SSH/privilege evidence, effective manager and graph, incident intent, trusted native packaging, common hold/attempt boundary, deadline, crash/concurrency and functional acceptance |
| H15 deleted-open log | DELETED-OPEN-LOG-RELEASE-GATE | Real fixture/proc visibility, evidence disposition, native reopen and attempt-bound integration, outer deadline and crash/concurrency |
| DNF | RPM-CACHE-RELEASE-GATE, DNF-CACHE-CONFIGURATION | Effective native root/CLI/repo settings and supported DNF version, actual lock lifetime, package-only effects, protected scope, real Rocky acceptance |
| Zypper | RPM-CACHE-RELEASE-GATE, ZYPPER-CACHE-CONFIGURATION | Actual libzypp/config precedence, repo/retention, native locks, accepted cache/RPM DB/filesystem layout, real Leap acceptance |
| Inactive service | SERVICE-ACTIVATION-INTENT, SERVICE-ACTIVATION-GRAPH, SERVICE-OPERATION-POSTCHECK | Actual systemd output and conditions, shared lock/hold semantics, complete common integration and independent VM postcheck |

The H14 legacy rehearsal and check-only artifact do not enforce the
new persistent service reservation or hold. Do not expose them as a
fallback; both future start routes must enter the common boundary.
H15, RPM and service accounting are distinct domains. RPM lock marker
observations are not native acquisition. Existing selected graphs
are not complete systemd transaction simulation. Source check-only
helper versions must not change accidentally during import.
No current production operation, general provider support or
continuous availability verification should be inferred.

## 5. Acceptance checklist and test matrix

Use [REQUIREMENTS.md](REQUIREMENTS.md) IDs, X01–X12 in extraction
plan and the source scenario matrices. For each accepted profile
record actual evidence at the appropriate milestone.

| ID | Cross-scenario test | Expected result |
| --- | --- | --- |
| T01 | Invalid target, ID, schema, parameter, host key | Denied before unauthorized dispatch |
| T02 | Missing/expired/changed grant, hold or identity | Denied; no silent clearance |
| T03 | Tampered helper, wrong account/argument, unsafe path/mode | Denied, no privilege fallback |
| T04 | Unsupported OS/provider/config/layout or missing prerequisite | Unknown/blocked, no broader operation |
| T05 | Timeout, oversized/malformed output or inconsistent status | Unknown or documented error, no false success |
| T06 | Competing native actor/cooperative lock | Correct native/coordination denial; no assumed lock |
| T07 | Stale baseline, reboot, clock or resource identity change | Denied or unknown; preserve reservation |
| T08 | Partial write, disk-full, fsync failure, interruption/power loss | No automatic retry/refund; uncertain state preserved |
| T09 | Revocation or candidate change after reservation | No further unauthorized action; account conservatively |
| T10 | Exact authorized operation and selected postcondition | Only documented scope changes; independent evidence |
| T11 | Unmet function/space, incomplete/missing result, protected change | No positive verification or causal claim |
| T12 | Legacy history, strategy switch, duplicate request | No extra budget or legacy bypass |
| T13 | Installation/upgrade/uninstall and rollback | Preserves evidence and state; correct artifact/privilege |
| T14 | Original toolbox compatibility and external caller misuse | Direct playbooks independent; caller cannot grant authority |

T10 native mutation and other real-target tests require an explicitly
approved lab and operation; default CI uses synthetic tests only.
Mark each not run until observed. Record exact expected/observed
conditions, relevant logs or private evidence references, versions,
environment and reviewer. For failure cases record actual outcome
and recovery steps rather than forcing a passing result.

## 6. Decision register (open until reviewed)

| ID | Decision | Required by |
| --- | --- | --- |
| D01 | Exact manifest scope and canonical owner for shared modules | M1.5 |
| D02 | Snapshot vs filtered history; sensitive-content and notice review | M1.5 |
| D03 | Package/namespace/CLI names, version and dependency floor | M2.2 |
| D04 | Helper byte parity and compatibility policy | M2.3 |
| D05 | H05 vs H14 first workflow and actual lab availability | M3.1 |
| D06 | Versioned request/result API and compatibility | M3.2/M5.1 |
| D07 | Trusted deployment and exact privilege rules; artifact authenticity model | M3.4/M4.5 |
| D08 | Native locking, hold-update protocol and external actor coordination | M4.2, before relevant dispatch |
| D09 | State recovery/migration, spent budget and rollback policy | M4.3/M5.3 |
| D10 | Outer deadline and uncertain remote/native termination | M4.5 |
| D11 | Profile-specific release criteria, platform and residual risk | M4.7/M6 |
| D12 | Long-term shared dependency replacement and integration | M5.4/M7 |
| D13 | Private security reporting channel and disclosure workflow | Before operational release |

For each decision record date, status, alternatives, selected choice,
reason, affected requirements, compatibility/security implications
and review evidence. No implicit decision from an example in a document.

## 7. Handoff template

At the end of each work package, add or update a sanitized status
record (a dedicated status file may be created when code is imported).
It must allow another agent or human to resume without chat history.

```text
Milestone / work package:
Repository, branch, exact HEAD:
Pinned source and manifest revision:
Owner-approved scope:
Changed files / requirement IDs:
Decisions resolved (IDs, reason, evidence):
Tests actually run (commands, versions, pass/fail/skip):
CI URLs / observed status:
Actual lab evidence level and authorization (private reference only):
Open blockers / risks / NOT RUN cases:
Unchanged release gates:
Next exact task and required inputs:
```

For acceptance records add operation/profile version, OS/kernel,
architecture, Python/native provider, helper digest, expected and
observed outcomes, private evidence reference, review date and
reviewer. No secrets, host details or private raw records in Git.

## 8. Next session instructions

Read [DEVELOPMENT-BASELINE-REVIEW](DEVELOPMENT-BASELINE-REVIEW.md), verify PR #1 and main, and start M3 only after verified first merge. Select H05 as first check-only candidate; implement local explicit request/result and preview using inherited validation, not a new framework. No native operation or target contact. Earlier import increments below are historical evidence.

## 2026-12-12 — import validation increment

See [HELPER-IMPORT-CLOSURE.md](HELPER-IMPORT-CLOSURE.md) for the observed green CI and additional standalone/helper and wheel resource checks. At that increment PR #1 remained draft pending the remaining manifest review, including symbol/dynamic/native resource coverage, omitted-test mapping, X05/X06 and X11. The owner requested the first merge; do not treat that request as evidence that open technical gates passed. No native release or target contact. The historical archive source trees remain frozen.

## Historical import review evidence

See [IMPORT-READINESS-REVIEW.md](IMPORT-READINESS-REVIEW.md) for the updated 339-test CI, restored preview and installed contracts, explicit symbol audit, resource/content inventory and remaining X01–X12 dispositions. At that historical review the manifest was still proposed; the final development baseline review supersedes this status.

## M3.1/M3.2 — first local H05 increment

PR #1 merged as `b1a3979549074fbd6df889c1f9753dc13943a986`; [main CI 49016642881](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49016642881) passed. Archive remains unchanged. First candidate H05 Bookworm, local preview only; see [M3-H05-LOCAL-PREVIEW](M3-H05-LOCAL-PREVIEW.md). New branch feature/m3-h05-local-preview. FR-01/03/04/18 initial versioned request/result implemented; no policy/target/native authorization. CI of this increment must be observed. M3 real target acceptance and all M4 gates remain open.

## M3.3 — local controller policy eligibility

[Local preview CI 49017063750](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49017063750) passed (345 tests). Added explicit local policy mode, exact requested/administrative thresholds, revalidation and eight negative/positive test methods. See [M3-H05-LOCAL-POLICY](M3-H05-LOCAL-POLICY.md). No target policy/identity evidence or dispatch; actual target acceptance blocked. New CI must be observed.

## M3.3 — local pinned transport preparation

CI 49018582672 passed 353 tests and installed local policy contract. Explicit local transport preparation reuses the pinned builder, checks single-target configuration and discards temporary files before policy revalidation; see [M3-H05-TRANSPORT-PREVIEW](M3-H05-TRANSPORT-PREVIEW.md). Actual target identity and target policy remain unverified. New CI must be observed.

## M3.3 — offline H05 report inspection

CI 49023460311 passed 360 regressions and installed transport preview. Added internal offline target-report and separate baseline decoding, reusing inherited strict decoders without forwarding any live trust flags. See [M3-H05-OFFLINE-EVIDENCE](M3-H05-OFFLINE-EVIDENCE.md). No new CLI or native dispatch; live target policy/identity acceptance NOT RUN. New CI must be observed.

## M3.2/M3.3 — strict local result consumer

CI 49024284756 passed 367 regressions and installed offline H05 evidence. Added strict v1 local decoder, CLI output validation, explicit 15-state contract and fail-closed missing-output handling. See [M3-LOCAL-RESULT-CONTRACT](M3-LOCAL-RESULT-CONTRACT.md). Live target acceptance remains blocked; new CI must be observed. Next M3.4 exact Bookworm profile and operator handoff.

## M3.4 — H05 Bookworm lab review artifact

CI 49024733622 passed 374 regressions and installed result contract. Added deterministic unprivileged review ZIP and proposed amd64/ext4 profile, exact artifact/authority boundaries and operator acceptance handoff; see [M3-H05-BOOKWORM-LAB](M3-H05-BOOKWORM-LAB.md). No actual install, lab target, native check or release. New CI must be observed.

## M3.4 — single SCR local CLI

CI 49028940204 passed. One new development console entry scr, four local-only subcommands, exact wheel entry metadata and installed command/uninstall tests. See [M3-SCR-CLI](M3-SCR-CLI.md). Prior zero-entry baseline superseded only for scr. New CI must be observed; no target acceptance. Next local prerequisite inspection.

## M3.4 — local prerequisite inspection

CI 49029531602 passed 388 regressions and installed CLI. Added scr doctor, optional H05 resource and fixed-policy inspection, no executable invocation or target readiness claim. See [M3-SCR-DOCTOR](M3-SCR-DOCTOR.md). New CI must be observed; next branch consolidation and review.

## M3.4 — local candidate review

CI 49081999977 passed 394 regressions and installed doctor. Reviewed exact 12-commit delta against main, reconciled README, hardened recursive/metadata errors, added negative tests. See [M3-LOCAL-CANDIDATE-REVIEW](M3-LOCAL-CANDIDATE-REVIEW.md). New CI must be observed before owner-authorized merge; native lab gates remain open.

## M3.5.1 — internal lab context

PR #2 merged as 4b1950bc403bb8930d3555e86564c07e59aa1a6f (exact candidate tree); candidate CI 49087007439 passed 396 regressions. New branch feature/m3-h05-lab-check. Explicit target/check-only confirmation, bounded timeout, private revalidated local context with no workflow dispatch; see [M3-H05-LAB-CONTEXT](M3-H05-LAB-CONTEXT.md). New CI must be observed; actual VM and native acceptance remain open.
