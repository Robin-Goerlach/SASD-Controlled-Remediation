# M3 H05 — local pinned transport preview

FR-02/05, SEC-01/03. Baseline `161ea3036f4d0589dc97325ed566d57f4e6067b4`: [CI 49018582672](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49018582672) passed all 353 regressions and installed policy checks.

An explicit local operator flag `--prepare-transport` requires `--check-policy`. It reuses the already-reviewed policy and frozen host-pin/Ansible builder. After matching the exact request, it constructs a single temporary private workspace under /tmp, containing one inventory host, one pinned Ed25519 host-key record and isolated Ansible configuration. It checks modes, exact inventory/key content, fixed SSH options (no config inheritance, no fallback known_hosts, no DNS key trust, no proxy, multiplexing, password or keyboard-interactive authentication, forwarding or key updates). Unknown or duplicate SSH options are rejected. The workspace is discarded before returning; the local context and policy are then revalidated. No process or connection is launched. The only new positive evidence is `transport_prepared=true` when the entire local preparation and revalidation succeed. `host_key_verified=false`, target_readiness=not_checked, target_contacted=false, approval_granted=false, execution_enabled=false and verification_passed=null remain unchanged. No key, fingerprint, raw config, path or resolved account/address is exposed. Failure denies or reports local I/O error, with fixed reasons. A revoked/changed pin or context after preparation yields no positive evidence. This does not claim cryptographic peer verification, target policy eligibility or a valid future dispatch token.

Run locally in an isolated development environment only, with separately provisioned administrator policy and explicit private inventory:
```sh
python -m sasd_admin.scr_preview --source-root /absolute/reviewed/checkout \
    --inventory /absolute/private/hosts.yml --check-policy --prepare-transport \
    < examples/scr-preview-request.example.json
```

Seven new tests cover workspace cleanup, absent policy, changed pin, modified configuration/target/key/modes, unavailable local I/O and fingerprint mismatch, with process and network calls forbidden. The frozen transport implementation and all imported source are untouched. Actual SSH wrong-key and correct-key cases, native target policy and delegated APT lock behavior remain NOT RUN pending explicit disposable VM approval.