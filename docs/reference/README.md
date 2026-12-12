# Historical upstream references — not executable SCR components

These byte-preserved text files are reference material only. The original Ansible toolbox remains their canonical owner. The `.txt` suffix deliberately prevents accidental Python test discovery, packaging, shell execution and application of historical AGENTS instructions. No historic command, policy or release instruction is authorization to contact or change a target. SCR AGENTS.md and current release gates govern.

The 0.36.5 directory preserves the five changed upstream files not byte-identical at their normal SCR paths and three existing regression/installation references for later targeted adaptation. The scope-reset directory preserves the seven documentation changes after the frozen implementation. Do not copy entire general CLI families into SCR simply to make the historical tool_catalog importable. Use the existing implementation as design evidence; adapt only required contracts, with tests and ownership review.

See [history review](../HISTORY-REVIEW-0.30.md) and [machine-readable audit](../history-review-0.30.json). All files here retain source bytes and the original MIT license at repository root.
