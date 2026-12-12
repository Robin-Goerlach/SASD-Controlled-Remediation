# Staged import report

Status: provisional M1/M2 snapshot on `feature/import-remediation-baseline`; owner authorized staged transfer, not main merge or native action. Source 0.36.5 remains unchanged. The source-identical snapshot commit is `85f6cc7dd923f9dc6890c29cfc2139ef3f2cc124`.

## Verified source transfer

230 source files match the pinned original Git blob ID and file mode. See [extraction-manifest.json](extraction-manifest.json) for all 342 source subtree paths, including exclusions. This is a staged inventory, not yet a complete reviewed dependency/ownership manifest.

| Classification | Files |
| --- | ---: |
| extract | 148 |
| temporary-vendored-dependency | 82 |
| reference-only | 7 |
| stay | 105 |

The 57 core files include the historical package initialization. The additional 33 source modules are pinned compatibility assets (transport, inventory, verification, probes, callbacks and controller). All seven maintenance YAML files, 24 diagnostic compatibility YAMLs and the full catalog are preserved for the inherited exact catalog/review tests. This is not a second canonical playbook library. Do not develop or publish the diagnostic collection from SCR. The original source owns it.

The transfer includes 42 original unit-test files and two syntax/catalog test scripts, 41 historical technical documents, ten laboratory files, six examples, three script wrappers, two manual pages, one result schema, and the example inventory. Source README, AGENTS, general diagnostics, CLI packaging and root server infrastructure are not imported as product components. Upstream general preview tests cover 201 commands and remain upstream; targeted retained preview coverage must be reviewed. The original check_install.sh expects all 26 tool entry points and is not suitable for SCR packaging.

## Compatibility and status

- Original source blob/mode identities verified using Git trees. No runtime source, helper version or fixture bytes changed.
- Relative and selected dynamic import review identified the compatibility modules included here. Full AST/symbol and non-Python resource closure is still open; CI may identify missing dependencies.
- Basic secret-pattern checks on copied text are not a full sensitive-content or third-party license audit. Source MIT notice is identical to SCR LICENSE.
- New development-only package metadata uses a provisional 0.1.0.dev0 version. The imported sasd_admin namespace still reports upstream 0.36.5; do not install it beside the old toolbox in the same environment. No console scripts registered.
- Independent CI is configured for the inherited test set, catalog/YAML syntax and isolated wheel install/import/uninstall. No real target, sudo installation or native mutation. Results pending when this report was written.
- X01 file identity observed; X02-X09 require actual results and review; X10 old repository not written by this transfer; X11 full review pending; X12 native gates preserved by identical source, independent negative tests pending. No laboratory acceptance.

## Next work

Review the manifest classifications, close dynamic/symbol and resource dependencies, inspect CI results and correct only extraction defects in separate commits. Compare deterministic helper artifacts against the pinned source using the exact reviewed builder inputs. Complete license/privacy review and compatibility tests before owner review of the staged branch. No source deletion, new recovery features or automatic merge. The original Ansible backlog proceeds independently.
