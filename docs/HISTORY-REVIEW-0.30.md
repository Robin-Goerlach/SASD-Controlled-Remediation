# SCR historical completeness review — upstream 0.30 to 0.36.5

Date: 2026-12-12. M1.2 / M1.4 / M2.3; NFR-03, NFR-06, SEC-05. Owner requested a historical completeness check and preservation of missing relevant work to avoid duplicate development. This is not final M1.5/M2.5 approval.

## Evidence and bounds

- Upstream [pre-0.30 tree](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/3a70eff1cd7e1da69f56f2c1f5f1d73254248162/ansible-toolbox) is the immediate predecessor of the first [0.30.0 policy commit](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/86721ab8169a9ae0f7d6f45225a341bf4cb71fab); the latter declares 0.30.0 in the package initializer.
- [Frozen 0.36.5](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox) and [scope-reset head](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/aaf377e019269fb50cc4716478d80d42eef205bc) compared to [SCR before this audit](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/commit/949da3b214f671dfd9a5f93b50741c8ab19e9d2c). GitHub compare reports 45 commits and 163 changed paths; independent tree comparison agrees. All 46 recursive trees (predecessor plus 45 commits) were untruncated; no file path visible at any of them is absent from the frozen source tree. Historical revisions of individual files are not all replicated; upstream Git remains canonical for those.
- 158 of 163 changed paths were already byte- and mode-identical at their normal SCR paths. Five exceptions are now preserved byte-identically as non-executable reference copies. Seven later scope-reset documentation changes are also preserved as references. All 15 new reference blobs were compared to original Git blob IDs before moving the SCR branch. The historical shell test is intentionally stored non-executable; its original mode is recorded.
- The previous [SCR CI run 48997490612](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/48997490612) completed successfully, including helper parity and both jobs. That run precedes this documentation increment.
- Machine-readable per-path records, exact commit list and reference provenance: [history-review-0.30.json](history-review-0.30.json). This supplements rather than changes the staged extraction manifest.

## Five exceptions and decisions

| Original file | Why preserve | SCR treatment |
| --- | --- | --- |
| README.md | Historical operation/CLI contracts and 0.36.5 boundary proposal | Original reference; do not overwrite SCR README |
| docs/PLAYBOOK-DEVELOPMENT.md | Scenario mapping, prior design and gates | Original reference |
| docs/PRODUCT-BOUNDARY-PROPOSAL.md | Rationale and outstanding extraction decisions | Original reference, superseded by later scope decision |
| pyproject.toml | Original 26 CLI tools, aliases, packaging and dependency contract | Original reference; do not install upstream console scripts |
| src/sasd_admin/tool_catalog.py | 21 added / 2 removed lines since predecessor include policy/check metadata, host/inventory requirements, temporary lock side effects and playbook-precheck-v1 result contract | Original reference; no duplicated active catalog |

The last exception is substantive reusable code, not just documentation. It imports the full upstream CLI registry, including absent diskctl, systemctl_tools, pkgctl, backupctl, secctl, hwctl, vmctl, containerctl, dhcpctl, webctl and cgroupctl. Blindly installing it would drag the general administration toolbox into SCR. Reuse its exact metadata and parser-driven design when the SCR-specific command interface is selected; do not recreate or expose a second general tool catalog. Consult the current retained playbookctl/playbook_catalog before any adaptation. Do not treat old metadata as an exhaustive authorization or current readiness contract.

## Additional test knowledge retained

The historical tests/test_preview.py (201 diagnostic/verification operations, mocked execution/network), tests/test_sasdctl.py (catalog coverage and declared parameter contracts) and tests/check_install.sh (upstream installation/entry-point contract) are now available verbatim under [reference/upstream-0.36.5](reference/upstream-0.36.5). These three files predate the range and are not part of the 163-path count. They are intentionally NOT discovered or executed as SCR tests: they expect the full upstream CLI suite. Extract applicable assertions for retained modules and SCR packaging in a later focused increment; record coverage differences. Do not claim their execution from their presence.

## Remaining boundaries

The active staged 230-file manifest, runtime modules, fixtures, CI configuration, package and native gates are unchanged by this audit. Historical reference paths use .txt, not live entry points or test paths. No change to source repository or main. Basic secret-pattern screening found no matching strings in the references; this is not a full sensitive-content or third-party review. No target contacted, no helper run, no privilege changes, no native acceptance. No claim that all 45 commits' semantic behavior or transitive dynamic/resource closure has been audited. Existing X03/X05/X06/X11 and owner review remain open; retained tests and helper parity must continue passing. Upstream remains authoritative for general diagnostics and the independently callable playbook library.

Before implementing any feature, search existing SCR code and tests, then this audit and original extraction manifest, then relevant historical reference or pinned upstream source. If an applicable implementation exists, adapt/reuse rather than write it again. Keep the canonical owner explicit and record any deliberate deviation.
