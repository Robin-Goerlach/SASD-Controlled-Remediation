# M3 H05 local preview — experimental contract v1

The first SCR merge is verified: main `b1a3979549074fbd6df889c1f9753dc13943a986`, [CI 49016642881](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49016642881) successful. This new development branch implements the smallest local-only H05 request/preview (FR-01, FR-03, FR-04, FR-18). H05 APT archive cleanup is selected as the first candidate; no target acceptance or apply is enabled. Reuses existing APT ID, inventory name/target validation, catalog loader and threshold integer checks. No new runtime dependency or installed entry point.

## Input and local invocation

The [synthetic request](../examples/scr-preview-request.example.json) is version 1, exact H05 operation ID, one explicit inventory alias and requested root-mount byte thresholds. Thresholds must be integers (booleans excluded), trigger >= 0, minimum >= 1, both <= 2^64-1 and trigger < minimum. These are requested constraints, not grants. Unknown keys, duplicates, unsupported operation/schema, multiple/wildcard targets, alternate mount and over 8192 bytes rejected. stdin must be a finite JSON input; byte bound does not imply a hard pipe read deadline.

From a reviewed checkout in a dedicated development venv with SCR wheel or source installed, using an explicit synthetic inventory with lab01 in sasd_targets and a non-root account:

```sh
python -m sasd_admin.scr_preview --source-root /absolute/reviewed/checkout \
    --inventory /absolute/private/hosts.yml < examples/scr-preview-request.example.json
```

The example does not provision inventory or rights. Paths are explicit local operator options; never parsed from request. Existing local trusted readers validate catalog and inventory. No default inventory lookup, policy load, SSH, executable lookup, native probe or mutation. Absolute .yml/.yaml inventory file required. No generic command, apply or check dispatch option. Missing CLI options are argparse usage errors, not JSON request results.

## Result contract

Schema 1, locally generated correlation request_id (not a grant/token), execution_mode=local-preview. On success: planned/exit 0, validated alias, fixed H05 ID, requested_constraints, catalog and playbook SHA256, local_validation_passed=true. Digests identify observed local bytes, not signatures or authorization. All results retain policy_checked=false, host_key_verified=false, target_readiness=not_checked, target_contacted=false, dispatch_attempted=false, changed=false, execution_enabled=false, approval_granted=false, verification_passed=null. Denied/exit 3 for malformed request or rejected local prerequisite; error/exit 5 for unavailable local I/O. Only fixed reason strings, no raw request, paths, resolved SSH address/account or exceptions on failure. No positive eligibility or effective policy constraints inferred from local validation.

## Tests and next work

Six test methods cover success, 20 malformed cases before any catalog/inventory read, explicit inactive/outside/root/unknown target rejection, untrusted or missing paths, private error suppression, unchanged inventory and bounded stdin. They mock target/process/network lookup and policy reads to fail if called. Isolated installed wheel contract also exercises the new preview. CI must be observed before claiming success. No original imported source, helper bytes, manifest or archive changed.

Next: review result schema and a narrowly scoped local policy-eligibility step using existing maintenance_policy.evaluate; no host contact until separately authorized, actual Bookworm profile, validated host identity, lab snapshot and independent console. Later M3 check-only helper requires separate deployment and rights review. All M4 native gates remain closed.