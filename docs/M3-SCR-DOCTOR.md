# M3.4 — Local prerequisite inspection

Baseline `6c594bf2927d1ca8d8262fbeffd145a6865ab7d7`: CI 49029531602 passed 388 regression tests and installed CLI checks. NFR-04/08, FR-18.

`scr doctor` inspects local Linux/Python, non-root identity, virtual environment, SCR distribution/entry metadata, PyYAML version and local PATH presence of ansible/ssh. It reads package metadata only, does not execute programs or check actual executable versions/trust. No network, privilege change, package installation, configuration repair or policy writing. Ansible is not required for local preview; tool absence is reported separately. An optional reviewed absolute source root invokes the existing in-memory H05 review artifact validator (no ZIP written). Explicit `--check-policy` also requires the source root and invokes the fixed trusted controller policy reader/parser only after resource validation. No target grant evaluated and no grant metadata exposed. Missing, inaccessible or rejected policy is distinct from valid structure; an empty valid policy is deny-by-default.

```sh
scr doctor
scr doctor --source-root /absolute/reviewed/checkout
scr doctor --source-root /absolute/reviewed/checkout --check-policy
```

JSON schema v1, mode local-doctor. Exit 0/inspected means mandatory local checks and any explicitly requested resource/policy checks passed; exit 3/blocked means one or more failed. A virtual environment warning or missing transport tools does not block the purely local inspection. Argument errors exit 2. lab_ready, native_accepted, approval_granted and execution_enabled always false; target_readiness not_checked. Presence/metadata and resource byte consistency do not establish executable trust, actual provider compatibility, full installed package integrity, policy eligibility or lab readiness. CI Python 3.12 only; declared minimum 3.9 is not a support claim. No automatic fix mode. Next: consolidate and review M3 branch before owner-authorized merge; native lab check still separately gated.