# M3.4 — SCR local development command

Baseline `8261e437747f87bd3c43d021a9071cf1a73ceeba`: [CI 49028940204](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49028940204) passed. FR-01/03/04/18, NFR-04/08; D03/D06 development CLI choice: exactly one installed console entry point, scr = sasd_admin.scr_cli:main. This intentionally supersedes the zero-entry-point import baseline only for SCR; all 51 inherited scripts remain absent. Existing module invocation remains available. No released stable API or native capability.

Use the command from an isolated non-root environment with the installed experimental wheel and separately reviewed source root. No default inventory or source path.

```sh
scr --help
scr --version
scr preview --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr policy-check --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr transport-preview --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr build-review-artifact --source-root /absolute/reviewed/checkout --output /absolute/private/staging/h05.zip
```

Four original local subcommands, fixed forwarding to the existing tested modules; no arbitrary commands, argument pass-through, policy override, sudo, target contact or apply. All three request commands preserve versioned JSON result/exit contract and read bounded stdin; argparse usage errors exit 2 with no result. Artifact command has its own existing JSON contract and writes only a new local staging ZIP. Help/version do not import the operational modules. Exact entry metadata and real installed script smoke tests, uninstall and all prior parity/legacy-absence checks are retained; wheel validator's explicit allowance is restricted to this exact console entry. No native acceptance. Next: read-only local prerequisite inspection and review of merge candidate; main merge requires owner authorization.

The fifth local subcommand, [doctor](M3-SCR-DOCTOR.md), inspects prerequisites without executing tools or repairing the installation.
