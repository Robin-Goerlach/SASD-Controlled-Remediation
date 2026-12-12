# Extraction plan — source preservation and controlled import

Status: owner-authorized provisional source transfer on the import branch.
See [IMPORT-REPORT.md](IMPORT-REPORT.md) and [extraction-manifest.json](extraction-manifest.json).
The 230-file snapshot and first independent CI are verified; complete
symbol/dependency review and final manifest approval remain open.
The original procedure below remains the final review gate; staged transfer
is not approval for native execution, main merge or source modification.
Read [AGENTS.md](../AGENTS.md), [architecture](ARCHITECTURE.md),
[requirements](REQUIREMENTS.md) and [roadmap](ROADMAP.md).

## 1. Immutable source references

| Item | Recorded value |
| --- | --- |
| Source repository | https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server |
| Historical development branch | feature/ansible-operations-toolbox |
| Implementation commit | cfbd2274ced3f23b44df0934cb0fc9e0363080d2 |
| Source version | 0.36.5 (not an SCR version) |
| Subtree | ansible-toolbox/ |
| Owner scope decision | aaf377e019269fb50cc4716478d80d42eef205bc |
| Observed source CI | 6/6 completed successfully for both commits |
| Destination | https://github.com/Robin-Goerlach/SASD-Controlled-Remediation |
| Proposed import branch | feature/import-remediation-baseline |
| License | MIT, original copyright and notices preserved |

Use the pinned implementation commit for code and historical artifacts.
Use the scope decision for the later owner instructions. Do not fetch
a moving branch as the import source. At the pinned implementation
commit the Git tree contains 342 tracked blobs under ansible-toolbox/
(including source, docs, scripts, YAML and tests). This is an analysis
universe, not an import count. Root LICENSE and relevant CI files are
outside the subtree and require review. The old project remains read-only.

SCR was initialized as a public repository with the original MIT
license and a project README. No private visibility assumption may
be used in the extraction process. Review every proposed addition and
any history that would become reachable before publishing it.

## 2. Ownership and classification

The old project retains canonical ownership of inventory, independent
diagnostics and verification commands, standalone Ansible playbooks and
server provisioning. SCR owns controlled remediation, scenario policy,
administrative holds, scoped privileged helpers, attempt accounting,
reviewed operation coordination and independent scenario postconditions.

| Classification | Meaning |
| --- | --- |
| stay | Old project retains ownership; not copied to SCR. |
| extract | Remediation-owned source and required assets transferred with provenance. |
| shared-interface | Explicit stable interface to an independently owned component; no duplicate implementation. |
| temporary-vendored-dependency | Minimal necessary pinned copy to establish parity; record owner, license, replacement path and review deadline/milestone. |
| reference-only | Historical planning or documentation linked by immutable commit; no code import. |
| unresolved | Mixed ownership, compatibility, security, license or dependency question; blocks approval of affected closure. |

No category automatically authorizes import. Mixed modules may require
symbol-level analysis. Do not use a filename wildcard or a version/date
cutoff as the final classification. Old code remains preserved even
after import; source deletion, branch rewriting or retirement is a
separate owner decision. No dependency from ordinary old playbooks
onto SCR. No two active canonical implementations.

## 3. Preliminary file and dependency inventory

The following table is based on the observed source tree and its
documentation. It is a set of analysis roots, not an exhaustive
dependency closure. Paths are relative to ansible-toolbox/ unless noted.

| Group | Candidate roots | Review required |
| --- | --- | --- |
| Policy and target trust | src/sasd_admin/maintenance_policy.py, apt_target.py, host_pin.py, service_target.py | Separate common trust/clock/account primitives from scenario policy and inventory integration. |
| H05 APT | apt_cleanup.py, apt_postcheck.py, apt_preflight.py, apt_privileged.py, apt_workflow.py, apt_target.py | Actual bundle builder and embedded inputs, native lock contract, archive-only deletion fixture, controller/target threshold intersection. |
| H06 scratch | scratch_bundle.py, scratch_cleanup.py, scratch_producer.py, scratch_target.py, scratch_workflow.py | Producer API and tmpfiles example, workspace lock, fixture cleanup, APT trust dependency. |
| H14 failed service | service_recovery.py, service_model.py, service_target.py, service_helper.py, service_bundle.py, service_privileged.py, service_apply.py, service_workflow.py, service_lab_gate.py, service_lab_review.py, service_native_review.py, service_graph.py, service_graph_review.py, service_endpoint.py, service_postcheck.py | Native deny gate, exact fixture bytes, legacy accounting, graph limits, HTTP and process evidence. |
| Inactive service and common service | service_activation.py, service_activation_target.py, service_activation_helper.py, service_activation_bundle.py, service_activation_privileged.py, service_activation_review.py, service_operation.py, service_operation_postcheck.py | Mandatory hold, H14 grant intersection, shared flock, legacy-history gate, new invocation verification; no common native integration yet. |
| H15 log reopen | log_reopen.py, log_reopen_probe.py, log_reopen_helper.py, log_reopen_bundle.py, log_reopen_privileged.py, log_reopen_holders.py, log_reopen_strategy.py, log_reopen_attempt.py, log_reopen_postcheck.py, log_reopen_integration.py | Exact synthetic fixture, signal strategy deny gate, holder limits, evidence retention, internal callback only. |
| RPM | rpm_cache_target.py, rpm_cache_preflight.py, rpm_cache_privileged.py, rpm_cache_helper.py, rpm_cache_bundle.py, rpm_cache_strategy.py, rpm_cache_attempt.py, rpm_cache_postcheck.py, rpm_cache_integration.py, rpm_lock_evidence.py | DNF versus Zypper behavior, protected metadata, selected lock hints versus actual native lock, shared provider budget. |
| Shared accounting | one_shot_ledger.py | Used by H15/RPM/common service; preserve storage semantics and existing schema wrappers. |
| Mixed controller/transport | playbookctl.py, remote.py, playbook_catalog.py, playbook_review.py, playbook_runner.py, inventory.py, cli_common.py, preview.py, callbacks/ | Analyze static/dynamic imports, exact operation registry, output, pinning and policy revalidation, avoid entire CLI duplication. |
| Verification and diagnostics | verifyctl.py, http_probe.py, relevant TLS/probe and CLI dependencies | Retain minimal independent checks; general commands stay with original toolbox. |
| Package metadata | pyproject.toml, src/sasd_admin/__init__.py, bin/, man/, completions/ | Actual entry points, package data, helper frozen init bytes; no mass import of general CLI names. |
| Registry and contracts | catalog.json, schemas/single-host-v1.schema.json, relevant maintain YAML, inventory.example.yml | Preserve required IDs/hashes and exact contracts; ordinary playbooks stay owned by source. |
| Tests | tests/test_apt_*, test_scratch_*, test_service_*, test_log_reopen*, test_rpm_cache_*, test_dnf_cache_configuration.py, test_zypp_cache_configuration.py, test_maintenance_policy.py, test_host_pin.py, test_remote.py, test_playbookctl.py, test_verifyctl.py, check_catalog.py, check_install.sh, check.sh, lab_smoke.py | Inspect actual imports, shared fixtures, hardcoded paths/counts, test helpers and negative cases; review remaining tests for indirect coverage. |
| Lab assets | lab/h14/, lab/h15/, lab/rpm-cache/, lab/service-activation/ | Preserve exact fixture bytes and modes, deny-by-default examples, acceptance matrices; no live state. |
| Example policy/workspace | examples/apt-target-policy.example.json, maintenance-policy.example.json, scratch-target-policy.example.json, service-recovery-target-policy.example.json, sasd-remediation.tmpfiles.conf | Confirm inert/deny-only content and document manual preparation; never auto-install. |
| CI and license | root LICENSE, .github/workflows/inventory-cli.yml, ansible-toolbox.yml, test.yml | Inspect actual jobs, dependencies, permissions and source-wide coupling; adapt only relevant checks for independent CI. |

Additional files may be required: transitive imports, helper archive
entry points, package resources, native command data, fixtures referenced
through Path objects, dynamically loaded callbacks, installed scripts
and tests importing other tests. Inspect actual code, not just this
table. Preserve source-specific tests and documentation even when a
public entry is intentionally excluded from SCR, or record the reason
and equivalent coverage.

### Documentation to preserve or reference explicitly

- APT-CACHE-MAINTENANCE, APT-TARGET-HELPER, APT-DELEGATED-CHECK,
  APT-CLEANUP-CANDIDATE, APT-WORKFLOW-ACCEPTANCE.
- SCRATCH-MAINTENANCE, SCRATCH-PRODUCER-API, SCRATCH-WORKFLOW-ACCEPTANCE.
- SERVICE-RECOVERY, SERVICE-RECOVERY-TARGET, SERVICE-RECOVERY-HELPER,
  SERVICE-RECOVERY-MANAGER-REVIEW, SERVICE-RECOVERY-GRAPH,
  SERVICE-RECOVERY-POSTCHECK, SERVICE-RECOVERY-LAB,
  SERVICE-RECOVERY-RELEASE-GATE.
- SERVICE-ACTIVATION, SERVICE-ACTIVATION-INTENT,
  SERVICE-ACTIVATION-GRAPH, SERVICE-OPERATION-BOUNDARY,
  SERVICE-OPERATION-POSTCHECK.
- DELETED-OPEN-LOG and its HELPER, HOLDERS, REOPEN, POSTCHECK and
  RELEASE-GATE documents.
- RPM-CACHE-MAINTENANCE, DNF-CACHE-CONFIGURATION,
  ZYPPER-CACHE-CONFIGURATION, RPM-CACHE-LOCKS,
  RPM-CACHE-POSTCHECK, RPM-CACHE-RELEASE-GATE.
- MAINTENANCE-POLICY, MAINTENANCE-SSH-TRUST, EXECUTOR-HARDENING,
  RESULT-CONTRACT, LAB-ACCEPTANCE, PLAYBOOKCTL, DEVELOPMENT-STATUS.

All listed names refer to Markdown files in the pinned source docs/
directory. Check each file and its relative links. Historical status
and old command examples must be preserved as provenance but labeled
historical in SCR. Do not accidentally present an old disabled command
as a new supported interface. The full original G/H hitlists are not
present in the pinned subtree and are not necessary for importing the
defined remediation scenarios. Do not invent missing scenario mappings.

## 4. M1 analysis procedure

Use a separate unprivileged worktree or clone. Before running any
source command, inspect its contents and side effects; never run the
source server provisioning entry points or codex-start against a host.
A read-only clone/fetch and Git object inspection are sufficient for
the first analysis. Verify source SHA, destination HEAD and clean
working tree. Record command/tool versions and any missing access.

1. Enumerate the complete pinned subtree with path, mode, blob ID,
   type and size. Inspect relevant root files and references. Check
   symlinks, submodules, binaries, generated archives and executable
   scripts; do not follow unknown filesystem links.
2. Build static Python import and symbol dependency graph, including
   imports within functions and optional imports. Inspect dynamic
   imports, package metadata, runtime resource lookups, environment
   assumptions, subprocess argv, callbacks and installed paths.
3. Build test/fixture graph. Trace tests that import other tests,
   embedded bytes/modes, fixed output formats, expected registry
   counts and CLI invocation paths. A passing subset must not hide
   failures caused by excluded dependencies.
4. Identify every helper bundle's exact module list, frozen version
   and initialization content, interpreter flags, archive metadata,
   expected digest, installed location and schema. Determine whether
   import can preserve byte identity. Do not run a helper as root.
5. Inventory scenario docs and gates; map each to requirements and
   roadmap IDs. Classify data/config assets and determine whether
   they are inert, private, sensitive or executable.
6. Assign ownership and classification to every relevant path, and
   symbols for mixed files. Record why omitted files are unnecessary.
   Resolve dependencies or label blockers. Compare old/new ownership
   and avoid backward dependency from the original project.
7. Review copyright, third-party notices and dependencies, including
   historical copies if a history import is proposed. Scan for secrets,
   private hosts, actual policy/state and raw evidence; do not include
   suspected sensitive bytes in public reports.
8. Produce the manifest, dependency/ownership report, proposed
   destination layout, compatibility matrix and unresolved issues.
   Commit analysis only on the agreed import branch. Stop for review.

## 5. Manifest deliverable and format

M1 creates docs/extraction-manifest.json and a review summary. Do not
create a placeholder claiming closure. The initial proposed schema
below is a documentation contract; formal JSON Schema is optional
until the format is reviewed.

| Field | Required information |
| --- | --- |
| schema_version | Manifest format version, initially proposed 1 |
| source | Repository URL, exact commit and subtree; separate scope-decision SHA |
| destination | Repository, proposed import branch and analysis base SHA |
| analysis | Date, tools, method, examined file count, limitations |
| entries | Per-file records including all fields below |
| unresolved | Blockers, affected entries, required decision and evidence |
| review | Status proposed/reviewed/rejected, reviewer and reviewed manifest commit; no invented approval |

Each entry records source path and commit, Git blob ID and/or SHA-256
of source bytes, Git mode, classification, symbol-level split where
necessary, reason, dependencies (path/symbol and dependency kind),
related tests/fixtures/docs, proposed destination path or null,
canonical owner, license/notice disposition, sensitive-content review
status, compatibility constraints and relevant requirement/gate IDs.
For temporary vendoring add the pinned origin, reason, replacement
contract and exit milestone. For unresolved entries add blocker.
For a transformed file record source and later destination hashes,
transformation rationale and test evidence in the import report.

Manifest review must establish that every import has its required
closure; every relevant excluded path has a rationale; no unknown
license/sensitive-content issue or unresolved required dependency
remains; test and artifact parity plan exists. A human maintainer
reviews the exact manifest revision before M2. A self-declared
review boolean is not approval.

## 6. History and import strategy

Recommended initial strategy: selective snapshot import from the pinned
commit, with per-file provenance and original history intact in the old
repository. A filtered history transfer may be considered only after
reviewing all reachable objects for scope, licensing and sensitive
content, and explaining the benefit. Do not mirror the repository
or push unrelated source history to a public destination.

M2 starts only after approval of the reviewed manifest. Check both
refs again. Import approved source bytes and Git modes first, preserving
relative paths where required. Keep license notices. Then use separate
commits for minimal packaging/path adaptations, CI and documentation.
Do not combine import with behavior changes or broad module renaming.
No automatic main merge. No source writes. No source cleanup.

Use an isolated development environment and verify the actual
controller dependency closure (source package: setuptools >=61,
Python >=3.9, PyYAML >=6,<7; source CI additionally installs
ansible-core >=2.19,<2.22 with Python 3.12). The final SCR packaging
may differ after review. Do not claim compatibility with every
Python version solely from package metadata. Audit Rocky 8 interpreter
constraints, DNF4 versus DNF5, native libzypp and ARM assumptions
at the appropriate later gate, not by broadening import.

Keep helper bytes frozen: preserve version constants, module ordering,
archive metadata, package init content, exact fixture files and
command/argument schemas. If byte parity cannot be maintained,
record the difference as a blocker to artifact interchangeability.
Any new artifact identity needs independent acceptance. Do not
replace an installed helper or grant sudo during M2.

## 7. Compatibility and test matrix

| Check ID | Baseline / target evidence required |
| --- | --- |
| X01 | Exact source commit, tree enumeration, source and destination hashes/modes, reviewed manifest coverage |
| X02 | Relevant upstream unit tests in isolated environment; record observed pass/fail/skip and source CI comparison |
| X03 | Transitive static/dynamic imports and standalone helper bundle dependency closure |
| X04 | Repeated independent helper builds, expected digest/version, archive members and deny-only arguments |
| X05 | Retained controller/target policy schemas, exact IDs, account/pinning and report decoder compatibility |
| X06 | One-shot and legacy state formats, locks, clock handling, partial records and no reset/refund |
| X07 | Exact fixture bytes/modes, retained YAML/catalog IDs/hashes where used, no new apply path |
| X08 | Isolated wheel/install/uninstall, minimal entry points and no collision with original installed toolbox |
| X09 | Independent CI using synthetic temporary fixtures, least permissions, pinned reviewed actions, no target secrets |
| X10 | Old repository unchanged; direct read-only playbooks and existing CLI contracts not dependent on SCR |
| X11 | Source/target license and notices, content/history scan, public-output privacy |
| X12 | All inherited release gates still closed; actual VM cases explicitly not run during import |

Upstream Inventory CLI workflow uses Python 3.12 and
unittest discover -s ansible-toolbox/tests -p 'test_*.py', then
installation and bash completion checks. Upstream Ansible syntax
workflow runs tests/check.sh with the declared Ansible range. These
are observed upstream commands, not final SCR commands. Inspect
test.yml and all referenced scripts for unrelated root infrastructure
tests; preserve applicable coverage rather than copying the root job
wholesale. Do not claim parity based only on the upstream 6/6 CI count.

If a test depends on excluded general toolbox modules, decide whether
to retain a minimal compatibility dependency, adapt the test with
equivalent assertions or keep it as an external compatibility check.
Record the reason. No silently dropped security regression tests.

## 8. Required output artifacts and stop points

M1 deliverables:
- reviewed candidate/ownership and dependency graph report;
- docs/extraction-manifest.json with complete classifications and hashes;
- proposed import/packaging layout and X01–X12 test plan;
- unresolved decision register and reviewed manifest commit.

M2 deliverables:
- approved imported source and relevant tests/fixtures/docs;
- docs/PROVENANCE.md (source SHA, mapping, hashes, notices and changes);
- docs/IMPORT-REPORT.md (actual counts, test commands, results, skips,
  deviations, artifact digests, unresolved gates, destination commit);
- minimal packaging and independent CI;
- revised README status, roadmap and next handoff.

Stop if source SHA is unavailable, manifest is not approved, a required
dependency cannot be resolved, private content/license is uncertain,
helper parity changes unexpectedly, relevant tests regress, or a release
gate is weakened. Record what can be verified; do not improvise
an alternative privileged path. No lab deployment or native action in
M1/M2. After import, only approved read-only M3 work proceeds.

## 9. Ready-to-use Codex handoff

The following original M1 prompt is retained as historical procedure.
For the next session, review and complete the staged manifest instead
of repeating the transfer; consult IMPORT-REPORT.md first.

> Work exclusively in Robin-Goerlach/SASD-Controlled-Remediation. Read
> AGENTS.md and all six foundation documents. Execute M1 only using the
> pinned upstream commit cfbd2274ced3f23b44df0934cb0fc9e0363080d2
> and the scope decision aaf377e019269fb50cc4716478d80d42eef205bc.
> Inspect the real Git tree, imports (including dynamic), packaging,
> fixtures, bundles, test dependencies, docs and CI. Produce the actual
> per-file/symbol manifest, ownership map, dependency closure and
> X01–X12 plan. Preserve source read-only and existing deny gates.
> Commit analysis on feature/import-remediation-baseline; stop for
> maintainer review. No source transfer, root, target access or new
> features. Report actual evidence and unresolved dependencies.

After the manifest is reviewed, the M2 prompt is:

> Import only the reviewed manifest revision into the approved
> development branch. Preserve source bytes, modes, license, provenance,
> helper contracts and release gates; separate import and adaptations.
> Execute the relevant isolated tests and X01–X12 checks. Document
> actual results, differences and blockers in PROVENANCE.md and
> IMPORT-REPORT.md. No source modification, real host, privilege
> provisioning, mutation, release or automatic main merge.

These are scoped task prompts, not blanket authorization for subsequent
lab execution. The original Ansible backlog proceeds independently
in the source project.
