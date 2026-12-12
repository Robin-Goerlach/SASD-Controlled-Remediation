# Import readiness review — proposed, not accepted

Date: 2026-12-12. Baseline `1afcee9e2199d74d531b5e2351f66ce384007268`; [CI 49014049350](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49014049350) both jobs successful. Owner requests first main merge when ready. This is a review candidate, not final manifest or native release approval. Main has not moved; PR #1 remains draft.

## Evidence since the previous review

- Exact Git tree comparison in SCR: all 342 source entries match the immutable archive at 9483c79b5e09943bb60be90f15d3ee11a2ff13a9, including 230 active copied blobs/modes. No dependency on the moving original branch for source recovery. The archive branch remains at 22688a35c5727f07242404d563146016ab96fe62.
- 339 inherited/adapted unittest cases passed; the two new preview test methods exercise 85 retained operations and four negative cases. 116 operations and three negative cases of the original 201-operation suite are intentionally outside the ten retained CLI families; original preserved. No general tool catalog restored.
- 133 Python source/test modules checked, 665 distinct local from-import symbol edges resolved; five additional synthetic symbol tests. Six standalone helper profiles and six helper-closure tests; no helper executed. Six wheel tests, 90 exact Python members, eight explicit resources, exact MIT notice. Installed parser and local catalog/preview passed in an isolated venv, 51 historical script names and aliases absent before/after uninstall, namespace removed.
- Read all 17 example/lab files: empty inventory, null/empty grants, expired non-clear maintenance hold, synthetic backup evidence/ledger, disposable fixtures and unexecuted acceptance template. No observed real configuration or private operational evidence in these files. Lab scripts and tmpfiles example are not inert when deployed; do not install or run them without scope approval.
- 245 active imported/reference text files screened; three synthetic scanner tests passed, zero high-specificity sensitive pattern hits. Two notice candidates (the two historical PRODUCT-BOUNDARY-PROPOSAL copies) are instructions to review notices, not third-party notice declarations. Original MIT license preserved; not proof that all copyright obligations or sensitive data have been identified.
- Direct dynamic-loading syntax inventory: zero matching source files. Sixteen resource syntax files reviewed: APT preflight/privileged reads fixed apt_target.py; apt_target checks its installed location; certctl/verifyctl use fixed TLS/HTTP probe paths; log_reopen/rpm_cache_preflight embed fixed probe source; remote locates callbacks; five bundle builders read member sources; service_native_review/service_postcheck read http_probe.py; inventory uses private sibling lock/backup/snapshot/damaged-file paths. Catalog and 31 YAML files remain explicit source-root assets. Policy, state, native commands and private inventories are external prerequisites. No general proof against alias/reflection/embedded dynamic execution or every native layout.
- X05/X06 selected assertion review: test_maintenance_policy verifies schema, host/account/UID/expiry and exact grant/threshold rejection including duplicate keys; test_host_pin and test_apt_privileged cover pins, caller, intersection and strict reports. test_service_operation verifies cross-scenario shared spent budget after reopening, revoked hold with accounting only, retained partial write and clock/identity rejection; test_rpm_cache_integration covers cross-provider no-refund and exact completion; test_log_reopen_attempt covers corrupt/symlink reservation, fsync failure and boot/clock identity. All these inherited tests pass; no physical crash/native lock/target acceptance implied.

## X01–X12 disposition

| Gate | Baseline evidence | Remaining review |
| --- | --- | --- |
| X01 | 342 archive/manifest entries and 230 copied bytes/modes match | Exact final manifest owner review |
| X02 | 339 regressions; preview adaptation and installed contracts | Map remaining general catalog assertions to retained parser/playbook contracts, record exclusions; no restoration of sasdctl |
| X03 | Static module and symbol graph, direct dynamic syntax and resource inventory, helper and wheel closure checks | Mixed-module symbol/attribute and indirect resource dependencies, explicit native prerequisites per selected profile |
| X04 | Repeated byte-identical builds, exact archive members/versions and standalone imports | Review all deny-only argument contracts and remaining compatibility assumptions; native validation later |
| X05 | Retained policy/pin/account/decoder tests and selected assertion review | Complete profile-by-profile contract mapping and deviations |
| X06 | Retained legacy/one-shot, shared domains, clock, partial write and no-refund tests | Complete state contract mapping; physical crash/native concurrency remain later acceptance |
| X07 | Original fixture modes/bytes, 31 catalog/YAML checks | Final manifest approval; no new native path |
| X08 | Exact wheel resources/license, local installed contract and uninstall; no CLI collision in isolated venv | Namespace coexistence deliberately unsupported; future public CLI is separate |
| X09 | Independent unprivileged CI passed | Check exact final merge candidate CI |
| X10 | No source-repository write by SCR in this increment; archive independent | Original project cleanup remains separately owned; no claim its moving branch is unchanged |
| X11 | MIT identity, 245-file pattern screening, 17 example/lab files read, two notice candidates inspected | Detailed remaining content/notice and dependency license review; no blanket assurance |
| X12 | Source bytes unchanged, inherited deny gates and negative tests intact | Final review; native VM tests explicitly NOT RUN |

## Decision and next work

The 148 extract / 82 temporary vendor / 7 reference / 105 stay classifications remain proposed. Temporary compatibility code stays frozen and upstream-owned with M5.4 replacement review; do not add a second general administration product. The full historical archive is not an active dependency and must never be merged. This document does not approve M1.5/M2.5. Complete remaining review and present the exact manifest revision to the owner before changing main. No native action, target contact, privileged installation or deployment. The owner-approved guiding principle now appears in both READMEs.
