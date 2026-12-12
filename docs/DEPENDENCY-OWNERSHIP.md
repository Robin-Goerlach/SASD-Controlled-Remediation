# Temporary dependency ownership — review disposition

Date: 2026-12-12. Baseline `275bcde138668246026d1a852ab997e4b19453fd`. The [manifest](extraction-manifest.json) retains all 342 source entries and their classifications. This increment assigns a concrete responsibility group and replacement rationale to all 82 temporary vendored files; no runtime source or classifications changed.

| Group | Files |
| --- | ---: |
| historical-cli | 5 |
| diagnostic-catalog | 25 |
| historical-contract | 3 |
| controller-contract | 8 |
| observation | 26 |
| inventory | 2 |
| namespace | 1 |
| transport | 11 |
| compatibility-test | 1 |

The original toolbox remains canonical for these dependencies. Keep exact source identity until an explicit, regression-tested replacement exists. General inventory, diagnostics, CLI catalog and standalone playbooks are not SCR product features. The 24 diagnostic YAML files remain only for the existing catalog contract; the 7 maintenance YAML files remain SCR-owned research candidates with native execution disabled. Do not copy excluded general tools back into active code. The eventual SCR CLI/registry and narrow observation/transport interfaces are separate work packages, not excuses to rewrite all upstream modules.

## X04 — actual artifact refusal evidence

[CI 49015195755](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49015195755) completed successfully, both jobs. The actual uninstalled helper script and five zipapps were built and tested locally under an explicitly non-root real/effective UID using isolated Python. All 66 invalid-argument cases returned the exact blocked envelope and exit 3; all 9 exact check-argument cases returned the expected privilege-denial envelope and exit 7. Both bool/null types and absence of verification/approval/change were checked. No target, sudo, valid privileged check, installation, or native action. 339 regression tests and 31 catalog/YAML checks also passed. This closes the missing automated artifact refusal check; native compatibility and privilege configuration still require separate profile-specific acceptance.

The owner authorized merge when ready and subsequent deletion of the import branch. Preserve history through a merge commit (not squash), verify both parent and tree identity, check main and its CI, and never delete or merge the archive. Repository automatic head deletion was disabled at review; the connected interface has no branch-delete action. Do not claim deletion unless verified. Final manifest readiness is not yet asserted: remaining X03/X05/X06/X11 review must be completed or explicitly scoped to later profile acceptance without weakening security.