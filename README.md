# SASD Controlled Remediation

[English](README.md) | [Deutsch](README.de.md) | [Deutsche Dokumentation](docs/de/README.md)

**Evidence-driven, policy-controlled recovery for Linux systems.**

> SCR should not simply detect a fault and execute an action. SCR should determine whether a specific corrective action is justified and permitted, carry it out in a controlled manner, and then independently verify whether it actually helped.

SASD Controlled Remediation (SCR) is a research and development project for the safe, traceable and narrowly scoped correction of operational faults on Linux systems. Its purpose is to bridge the gap between detecting a problem and carrying out a justified corrective action.

The project is designed for system administrators, infrastructure engineers and operators of small or heterogeneous Linux environments who want to reduce repetitive recovery work without surrendering administrative control.

> **Development status: experimental — reviewed development baseline; native acceptance pending.**
>
> This repository is the new home for the controlled-remediation research developed within the SASD Ansible Operations Toolbox. The selected source snapshot and compatibility dependencies are documented in the [development baseline review](docs/DEVELOPMENT-BASELINE-REVIEW.md). The upstream prototype contains substantial check-only and laboratory-tested components, but no production-approved native remediation path. The capabilities described below distinguish inherited prototype work from the intended product. Do not deploy the prototype as a production self-healing system.

## Table of contents

- [Engineering documentation](#engineering-documentation)
- [Motivation](#motivation)
- [Project objectives](#project-objectives)
- [Scope and project boundaries](#scope-and-project-boundaries)
- [Design principles](#design-principles)
- [Architecture](#architecture)
- [Remediation lifecycle](#remediation-lifecycle)
- [Security and trust model](#security-and-trust-model)
- [Initial remediation scenarios](#initial-remediation-scenarios)
- [Illustrative operational examples](#illustrative-operational-examples)
- [Platform and deployment strategy](#platform-and-deployment-strategy)
- [Development status and provenance](#development-status-and-provenance)
- [Development roadmap](#development-roadmap)
- [Testing and acceptance](#testing-and-acceptance)
- [Getting started](#getting-started)
- [Contributing](#contributing)
- [Related projects](#related-projects)
- [License](#license)

## Engineering documentation

The following foundation documents define how SCR will be extracted, developed and accepted. They are design and work instructions, not evidence that the planned functionality is already implemented.

| Document | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Binding development scope, safety boundaries, testing and handoff instructions |
| [Architecture](docs/ARCHITECTURE.md) | System boundaries, component responsibilities, lifecycle and inherited design |
| [Requirements](docs/REQUIREMENTS.md) | Traceable functional, security and nonfunctional requirements with acceptance criteria |
| [Extraction plan](docs/EXTRACTION-PLAN.md) | Pinned source, candidate inventory, manifest review, reproducible import and Codex handoff |
| [Roadmap](docs/ROADMAP.md) | Milestones, concrete work packages, scenario gates, open decisions and handoff |
| [Security policy](SECURITY.md) | Threat model, reporting, data handling, privilege and release policy |

**Current engineering task:** consolidate the experimental H05 local controller for review, then prepare a separately authorized Bookworm lab check. See [M3 local review](docs/M3-LOCAL-CANDIDATE-REVIEW.md). No native action or privileged installation. The original Ansible toolbox remains independent.

## Motivation

Monitoring systems can detect a full filesystem, an unavailable service or an unexpected resource condition. Configuration management and administration tools can execute corrective commands. Neither fact alone establishes that a particular corrective action is appropriate at the time it is requested.

A service may be inactive because an administrator deliberately stopped it. A package cache may contain the last available copies of software needed for offline recovery. A process holding a deleted log file may be involved in an incident investigation. A command may return successfully while the original problem remains unresolved.

Uncontrolled recovery can therefore create a second incident, interfere with maintenance, destroy evidence or repeatedly perform an ineffective action.

SCR investigates how a remediation request can be constrained by explicit administrative intent, current target-side evidence, limited privileges, durable attempt records and independent verification of the resulting state.

The central question is not simply **"Can this command be executed?"** but:

> **Is this exact corrective action justified, permitted and sufficiently constrained on this exact system, and what evidence supports its outcome?**

## Project objectives

The intended product is a modular remediation framework that enables an administrator or an external automation system to:

- Identify an explicitly supported recovery operation for a known problem.
- Establish the identity of the target and the applicable administrative policy.
- Check operational prerequisites and administrative holds before considering a change.
- Restrict execution to a reviewed action with typed, bounded parameters.
- Prevent overlapping or uncontrolled repeated remediation attempts within a defined scope.
- Perform only the explicitly authorized change through the minimum necessary privilege boundary.
- Independently observe the expected functional or resource condition after an attempted action.
- Record meaningful outcomes, including partial progress, uncertainty and the need for human intervention.
- Integrate with existing administration and monitoring tools without requiring their replacement.

The initial goal is not maximum scenario coverage. It is one practically useful, reproducible and demonstrably constrained end-to-end workflow on a disposable Linux system. Further scenarios should reuse proven components instead of growing the framework before its basic usefulness has been established.

## Scope and project boundaries

SCR is the **controlled recovery layer**, not a general-purpose administration suite.

| Responsibility | Owning component |
| --- | --- |
| Detect faults and produce alerts | External monitoring system |
| Manage inventory and collect general diagnostics | SASD Ansible Operations Toolbox or another administration tool |
| Provide individually callable Ansible playbooks | SASD Ansible Operations Toolbox |
| Evaluate a bounded remediation request and applicable policy | SCR |
| Enforce target-side constraints and limited privilege | SCR, together with the operating system |
| Execute an approved, supported operation | A reviewed execution adapter or target helper |
| Observe postconditions and account for the attempt | SCR and independent verification tools |
| Schedule work, route events and define business priorities | External systems or administrators |
| Provision infrastructure and manage server roles | Infrastructure/configuration-management projects |

The original Ansible toolbox must remain independently usable. SCR should consume stable interfaces where useful; it must not become a mandatory dependency for ordinary diagnostic commands or playbooks.

### Non-goals

SCR is not intended to be:

- A monitoring platform, metrics database, alert manager or scheduler.
- A replacement for Ansible, systemd, native package managers or configuration management.
- A general remote shell, arbitrary command execution service or unrestricted sudo interface.
- A fully autonomous system that chooses its own administrative objectives.
- An automatic disaster-recovery or security-incident response platform.
- A guarantee that every failure can be repaired, or that a successful postcheck proves causality.

An always-on agent, fleet-wide mutation, distributed coordination service and generic event router are outside the initial product scope. New dependencies or execution mechanisms must have a concrete, justified use case.

## Design principles

| Principle | Meaning |
| --- | --- |
| Administrative intent first | A technical state is not necessarily a fault. Desired state and permitted action must be explicit. |
| Fail closed | Missing, stale, contradictory or unsupported evidence cannot authorize a change. |
| Least privilege | Grant only the exact capability required for an approved operation. |
| Separation of observation and authority | A monitoring alert, diagnostic result or successful precheck does not grant permission. |
| Explicit operation scope | Identify one target, one reviewed operation and its permitted resource scope. |
| Bounded execution | Limit time, output, resource traversal and the number of attempts. |
| Evidence preservation | Avoid unnecessary changes to logs, data, backups, integrity records and recovery material. |
| Independent verification | Check the expected result separately from the corrective command's return code. |
| No silent retries | Uncertain or failed attempts require an explicit disposition; changing strategy must not bypass an exhausted budget. |
| Modularity and minimal dependencies | Reuse existing Linux facilities and small, testable components where they suffice. |
| Practical validation | Distinguish implemented code, simulated tests, real-machine acceptance and release approval. |

## Architecture

The following diagram describes the intended architecture. It is a design overview, not a claim that every integration is already available.

```mermaid
flowchart TD
    M[External monitoring] --> R[Explicit remediation request]
    A[Administrator] --> R
    R --> C[SCR controller]
    P[Administrator-owned controller policy] --> C
    D[External diagnostics and inventory] --> C
    C --> E[Evidence and eligibility checks]
    E --> B[Target-side security boundary]
    T[Target policy and administrative holds] --> B
    B --> L[Scoped lock and attempt accounting]
    L --> X[Reviewed operation adapter]
    X --> H[Linux target resource]
    H --> V[Independent postcondition observation]
    V --> O[Structured outcome and attempt record]
    O --> A
    O --> M
```

All failed or uncertain prerequisites terminate or suspend the workflow rather than opening an alternative execution route. No stage may treat an earlier positive observation as permanent authorization.

### Controller

The controller is intended to validate the operation identifier, typed constraints, target identity, policy applicability, execution limits and result contract. It coordinates observation and, only for a separately released scenario, the corresponding constrained execution request.

### Target-side security boundary

A target must not blindly trust the controller's assertions. The inherited design includes independent local policy, caller identity checks, trusted file access, short-lived grants and operation-specific delegated helpers.

Selected check-only helper prototypes are designed as reproducible Python bundles installed under administrator-controlled paths. A future mutation helper must be explicitly reviewed and installed through a trusted process. Running a user-writable source checkout as root is not an acceptable deployment model.

### Operation adapters

An adapter implements or invokes one reviewed native operation. Ansible may provide transport and execution facilities, but it is not itself the authorization boundary. Native package managers and systemd remain responsible for their own operating-system semantics.

Adapters must document supported provider versions, expected inputs, affected resources, possible side effects, native concurrency requirements, time limits and postconditions. Unsupported combinations fail closed. No fallback to a broader command is permitted.

### Evidence and verification

Evidence is collected for a particular target, operation and time window. The intended result model distinguishes observed facts from inferred eligibility and actual verified outcomes. A returned exit code, a digest or a running process is useful evidence, but none is a complete proof of authorization or repair.

### Attempt accounting

The prototype contains cooperative locks and durable reservation/completion records for selected scenarios. These are intended to prevent duplicate SASD operations and retain evidence when execution is interrupted.

The initial one-shot laboratory profiles deliberately do not replenish their attempt budget automatically, even after a positive result. They are not yet a general-purpose retry or cooldown framework.

## Remediation lifecycle

A future released operation should follow this sequence:

| Stage | Required behavior |
| --- | --- |
| 1. Request | Accept an explicit operation and target, not arbitrary command text. |
| 2. Identify | Resolve and verify the target and execution identity. |
| 3. Observe | Collect fresh, bounded evidence of the problem. |
| 4. Authorize | Intersect controller and independent target constraints; respect holds and explicit approval. |
| 5. Coordinate | Acquire the relevant cooperative lock and establish the applicable attempt budget. |
| 6. Prepare | Capture a suitable baseline and durably reserve the attempt before mutation. |
| 7. Revalidate | Check that the relevant policy, target, resource and operation assumptions still hold. |
| 8. Execute | Perform the exact reviewed action, only if that operation has been released for the environment. |
| 9. Verify | Independently observe the expected postconditions and protected resource state. |
| 10. Account | Record the outcome and return a structured result; escalate uncertainty rather than retrying silently. |

The ordering and atomicity of individual checks must be defined for each operation. In particular, native locks and external administrator actions require additional coordination beyond a cooperative SCR lock.

The inherited prototype already includes internal rehearsals of parts of this lifecycle. Those rehearsals use substituted actions and synthetic evidence; they do not establish that a real native operation is ready for production.

### Result semantics

| Example classification | Interpretation |
| --- | --- |
| `review_candidate_only` | Selected preconditions suggest further review is worthwhile. Not authorization. |
| `administrative_block` | Administrative intent, a hold or its validity prevents progression. |
| `blocked` | Required constraints are not satisfied or the operation is not released. |
| `selected_conditions_observed` | Specified postconditions were observed. Not necessarily causal repair or complete integrity verification. |
| `unknown` | Available evidence is inadequate or inconsistent. Human review is required. |
| `not_dispatched` | An accounted attempt did not reach its intended dispatch step. |

These identifiers are examples from the source prototype, not a finalized public API. The new repository will establish and document a versioned result contract. It must not turn uncertainty into a success merely to simplify integration.

## Security and trust model

SCR treats a remediation request as untrusted until the relevant identity, scope, administrative constraints and evidence have been established. The design assumes that trusted operating-system components, the administrative policy authority and the installed helper artifacts are within the defined trust boundary.

The security model is intended to address accidental and malicious requests, stale monitoring information, wrong-target selection, excessive privileges, unexpected filesystem layouts, duplicate attempts, conflicting recovery actions and interrupted execution. It does not claim resistance to a fully compromised root account, kernel or hypervisor.

### Administrative policy and holds

The inherited service-activation design distinguishes three desired runtime states:

- `running`: the service is intended to run.
- `stopped`: the service is intentionally stopped.
- `on-demand`: activation is controlled by a legitimate demand mechanism.

A desired state of running does not itself permit a start. The target-side review also considers the disposition of a previous stop and an independent administrative hold.

| Hold mode | Intended meaning |
| --- | --- |
| `clear` | An explicit, current reviewed clearance exists. Other gates still apply. |
| `maintenance` | Planned administrative maintenance is in progress. |
| `intentional-stop` | An administrator deliberately stopped the service. |
| `security-isolation` | A resource is isolated for security reasons. |
| `manual-recovery` | Recovery is being handled manually. |

Missing, malformed or expired clearance does not authorize an action. A non-clear hold does not automatically disappear when its review window expires. A new explicit review is required. This mechanism is currently developed for the selected lab service scenarios, not a universal enforcement system for every Linux resource.

### Identity and privilege separation

Planned operational protections build on explicit target selection, SSH host-key pinning, independent local account checks, administrator-owned policies, fixed helper entry points and exact operation arguments. The controller must not be able to grant itself additional target permissions.

The project rejects general shell passthrough, arbitrary paths or unit names in privileged helpers, unrestricted passwordless sudo and implicit diagnostic privilege escalation. Reproducible helper digests help identify expected artifacts; they are not digital signatures or a complete attestation of host integrity.

### Concurrency and durable records

The common service-operation prototype coordinates selected failed-service and inactive-service scenarios through a shared cooperative lock and one-shot budget. The RPM prototype likewise shares an attempt budget between DNF and Zypper.

A partial record, interrupted write or uncertain completion must not silently restore the attempt budget. Real power-loss behavior and interaction with native package-manager locks, systemd jobs and administrator actions remain acceptance requirements. Existing legacy H14 code must not be used to circumvent the common boundary.

### Evidence protection and limits

Read-only probes should avoid unnecessary payload access and private output. Filesystem operations must consider mount boundaries, symbolic links, ownership, file identity, hard links and time-of-check/time-of-use risks. Selected metadata comparisons are not cryptographic content-integrity proofs.

Logs, user data, backups, databases and recovery artifacts must not be treated as disposable merely because storage is under pressure. No automatic integrity-baseline reset, generic log deletion or arbitrary process termination is part of the initial scope.

A cooperative deadline does not guarantee that all kernel I/O can be interrupted. Native locks and independently administered resources can change after observation. These limitations must be reflected in release decisions and outcome reporting.

## Initial remediation scenarios

The following table describes the source prototype to be extracted, not currently installed functionality in this repository.

| Scenario | Inherited development work | Outstanding requirements |
| --- | --- | --- |
| APT download cache (H05) | Target policy, check-only helper, archive-only cleanup candidate, independent filesystem postcheck and fixture rehearsal | Native integration, exact lock and scope validation, real Debian acceptance |
| Dedicated scratch workspace (H06) | Bounded cleanup candidate, producer lifecycle, cooperative workspace lock and check-only readiness | Producer integration, actual target acceptance and approved native apply |
| Failed systemd service (H14) | Exact synthetic service profile, manager and dependency review, endpoint checks, attempt accounting and deny-only release gate | Common boundary integration, actual systemd and functional acceptance |
| Deleted-open log file (H15) | Exact synthetic log-reopen profile, selected holder observations, bounded postcheck, one-shot accounting and rehearsal | Native reopen acceptance, evidence protection and operational release |
| DNF4 package cache | Selected cache and configuration observation, check-only lock evidence, package-only strategy and protected metadata postcheck | Native lock acquisition, effective root/repository configuration, real Rocky acceptance |
| Zypper package cache | Selected configuration/layout checks, retention checks, lock evidence and package-only postcheck | Effective libzypp settings, native locks, filesystem/DB layout and real Leap acceptance |
| Inactive systemd service | Explicit desired state, administrative holds, selected graph and condition review, shared service accounting and functional postcheck | Complete integration and real lab acceptance |

None of these scenarios is currently approved for production mutation. Existing source prototypes remain valuable research assets even where their conservative assumptions prevent operation on common configurations.

### Future extension areas

After the first accepted workflows, the framework may be extended to narrowly scoped service reloads, resource-pressure handling, application-specific recovery, network-service recovery and storage-related maintenance. Such extensions require a concrete use case, a reviewed resource boundary, adequate privileges and an independently testable postcondition.

High-risk operations, such as changing routing or firewall rules remotely, repairing filesystems, altering RAID/LVM layouts, deleting database data or forcing reboots, are not implicit capabilities of this framework. They require separate design and explicit approval, or remain manual procedures.

## Illustrative operational examples

These are conceptual examples rather than runnable commands.

### Example 1: A full root filesystem

A monitoring system reports low available space. Diagnostics indicate a large package download cache. A proposed remediation must first establish that the cache is on the affected filesystem, contains recoverable package downloads and is not subject to a retention or incident hold. It must also establish appropriate native locking and the exact cleanup scope.

An independently measured increase in free space and a reduction in selected cached files may support a positive observation. If protected metadata changes, packages cannot be recovered, the target layout is unknown or the required space is not available, the workflow must report that limitation rather than broadening the cleanup.

### Example 2: An inactive web service

A service monitor observes an inactive service. The declared desired state is running, but the administrator has set a maintenance hold. The correct result is to block the request, even if the maintenance window has elapsed.

Following an explicit reviewed clearance and all remaining technical gates, a future supported activation could be attempted. Verification would need to distinguish a newly running instance from a stale or unrelated process and observe the expected functional endpoint over multiple samples.

### Example 3: A failed recovery attempt

A corrective operation is interrupted after its reservation has been written. The next request must not assume that nothing happened. The persistent record may represent a partially executed or uncertain action. Human review is required before a new attempt can be considered under an accepted policy.

## Platform and deployment strategy

Linux is the target platform. Python is the primary language of the inherited prototype; its controller package declares Python 3.9 or newer and PyYAML 6.x. Individual standalone target helpers and native providers have their own compatibility requirements. Final packaging and dependencies for SCR will be established during extraction.

| Platform | Intended validation order and focus |
| --- | --- |
| Debian 12 Bookworm | Primary reference environment and first real-machine acceptance |
| Debian 13 | Regression and compatibility validation |
| Rocky Linux 8, 9 and 10 | Version-specific DNF, Python and RPM layout review |
| openSUSE Leap 15.6 and 16.0 | Version-specific Zypper/libzypp and filesystem layout review |
| Raspberry Pi / ARM Linux | Resource-conscious validation on supported hardware and operating systems |

The listed versions describe the inherited test plan, not a support guarantee or recommendation to deploy an obsolete distribution. Verify vendor lifecycle and platform compatibility before adoption. DNF5, alternate RPM database aliases, Btrfs/subvolumes, separate mounts and other provider-specific layouts require explicit review rather than assumed compatibility.

The intended architecture should support smaller systems and avoid unnecessary always-on services. No mandatory Kubernetes cluster, central database or message broker is planned for the MVP. Controller and privileged helper deployment will be documented only after the actual packaging, dependencies and security boundaries have been validated.

## Development status and provenance

SCR originates in the [SASD Multi-Purpose Linux Server repository](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server), specifically its Ansible Operations Toolbox.

The original toolbox evolved from an inventory manager, ad-hoc administration tools and individually callable Ansible playbooks into a research prototype for controlled recovery. This dedicated repository preserves that work as a distinct product direction while allowing the original toolbox to continue its playbook development independently.

| Source reference | Value |
| --- | --- |
| Source branch | `feature/ansible-operations-toolbox` |
| Stabilized source version | `0.36.5` (upstream version, not an SCR release) |
| Frozen source commit | [cfbd2274ced3f23b44df0934cb0fc9e0363080d2](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/cfbd2274ced3f23b44df0934cb0fc9e0363080d2) |
| Original scope decision | [aaf377e019269fb50cc4716478d80d42eef205bc](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/aaf377e019269fb50cc4716478d80d42eef205bc) |
| Source baseline CI | Six successful workflow runs (push and pull request) |
| Real-machine acceptance | Pending |
| SCR extraction | Staged on feature/import-remediation-baseline; manifest and parity review pending |
| Production release | Not available |

The entire source toolbox contains 103 Python source files, 66 test files, 26 primary administration CLIs, 201 diagnostic command names and 31 registered playbooks at the stabilized development stage. These are upstream toolbox figures, not the size or functionality of SCR. Only the relevant remediation implementation and its necessary dependencies, tests, fixtures and documentation will be extracted.

The source is preserved in place. Extraction must identify canonical ownership, record provenance, retain license notices, review shared imports and avoid long-term maintenance of two independent copies of the same implementation. No source deletion or removal of existing safety checks is implied.

Relevant source documents include:

- [Original scope return](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/aaf377e019269fb50cc4716478d80d42eef205bc/ansible-toolbox/docs/ORIGINAL-SCOPE-RETURN.md)
- [Development status](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/aaf377e019269fb50cc4716478d80d42eef205bc/ansible-toolbox/docs/DEVELOPMENT-STATUS.md)
- [Common service operation boundary](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-BOUNDARY.md)
- [Common service postcheck](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-POSTCHECK.md)
- [RPM cache release gate](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/RPM-CACHE-RELEASE-GATE.md)

## Development roadmap

The roadmap favors early usable increments over an indefinitely expanding research prototype. It is a work order, not a release schedule.

| Milestone | Deliverable | Acceptance gate |
| --- | --- | --- |
| M0 — Project foundation | Repository scope, README and license | Clear product boundaries and honest status |
| M1 — Extraction analysis | File/dependency manifest, ownership map, source provenance and review of sensitive content | Reviewed import plan with no loss of relevant work |
| M2 — Reproducible import | Relevant modules, tests, fixtures, documentation and independent build/CI | Reproducible test results, preserved safety gates and documented dependency contracts |
| M3 — Read-only MVP | Installable controller and a selected check-only target workflow on Bookworm | Real SSH/identity/permission checks, negative cases and documented installation |
| M4 — First controlled operation | One narrowly scoped and explicitly approved maintenance workflow, selected after prerequisite review | Real disposable-VM execution, independent verification, protected resource review and fault acceptance |
| M5 — Common remediation contracts | Stabilized policy, operation, attempt and result interfaces; common service integration | No bypass or regression; tested failure and interruption handling |
| M6 — Provider expansion | Additional accepted scenarios and distribution profiles | Per-provider native lock, configuration and compatibility evidence |
| M7 — External integration | Documented adapters for administration tools and monitoring callers | Explicit trust/authority boundary and versioned compatibility |

APT download cache recovery or the synthetic lab service is a candidate for the first controlled operation; the choice must follow the actual dependency and safety review. No target-changing operation is released merely because its milestone is described here.

## Testing and acceptance

Development must keep four kinds of evidence separate:

1. **Implementation:** code and documentation exist.
2. **Automated regression evidence:** unit, integration, syntax and negative tests pass in CI.
3. **Target acceptance:** behavior is observed on a disposable system using the actual operating-system/provider versions and permissions.
4. **Release approval:** the specific operation, environment, residual risks and deployment instructions have been reviewed.

Automated tests should cover policy mismatch, stale evidence, unsupported platform, incorrect target identity, malformed reports, unexpected privileges, altered helper artifacts, lock contention, partial state writes, clock changes, timeout, unexpected resource changes and unmet postconditions.

Laboratory tests must include the actual package-manager or systemd behavior, native concurrency boundaries, interruption and recovery behavior, independent outcome measurements, evidence preservation and rollback or manual recovery procedures where applicable.

Each acceptance record should identify the exact commit, environment, operation profile, expected and observed behavior, evidence reference and remaining limitations. Synthetic tests and successful CI do not replace this work.

## Getting started

The reviewed import baseline is on main; this M3 candidate adds a single experimental local-only `scr` command. See [import report](docs/IMPORT-REPORT.md), [provenance](docs/PROVENANCE.md) and the [CLI guide](docs/M3-SCR-CLI.md). There is no supported production installation or remote/apply command.

To follow or contribute to development, clone the repository using the read-only retrieval command:

```sh
git clone https://github.com/Robin-Goerlach/SASD-Controlled-Remediation.git
cd SASD-Controlled-Remediation
```

For local development, select the reviewed candidate revision, build and install its wheel in a separate non-root virtual environment (declared Python >=3.9; CI reference 3.12). Keep the reviewed checkout for catalog and helper resources. Start with `scr --help` and `scr doctor --source-root /absolute/reviewed/checkout`. See [doctor](docs/M3-SCR-DOCTOR.md) for limitations.

Review this README, the [license](LICENSE) and the pinned upstream documentation before proposing code changes. The reviewed development baseline passed 339 regression tests, 31 catalog/YAML checks, artifact byte parity, 75 unprivileged refusal cases and isolated package checks. See [development baseline review](docs/DEVELOPMENT-BASELINE-REVIEW.md) for precise limitations.

Do not install privileged helpers from a writable checkout, grant broad sudo permissions or run the upstream experimental recovery code on production hosts. Any future target installation and mutation require an operation-specific, documented acceptance and authorization process.

## Contributing

Contributions should be small, reviewable and tied to a concrete operational problem. Describe the affected component, trust boundary, expected preconditions, possible side effects, result contract and negative tests. Prefer reusing an existing reviewed primitive over creating a parallel framework.

Keep code readable, dependencies justified, interfaces explicit and security-sensitive behavior documented. Preserve the distinction between an observation, an eligibility decision, authorization and verified outcome. Do not weaken existing release gates to demonstrate an action.

Report ordinary defects and feature proposals through [GitHub Issues](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/issues). Do not publish credentials, private inventory, raw sensitive diagnostics or live incident evidence. For security-sensitive defects, follow [SECURITY.md](SECURITY.md) and contact the maintainer privately before publishing exploit details; a dedicated disclosure contact remains to be established.

## Related projects

- [SASD Multi-Purpose Linux Server](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server) — infrastructure provisioning and the original independently callable Ansible Operations Toolbox.
- [Automating Unix SysAdmin](https://github.com/Robin-Goerlach/Automating_Unix_SysAdmin) — historical research into Unix administration and monitoring technologies.

SCR complements these projects rather than replacing them. Modern recovery logic should not be duplicated in the historical research environment or made a prerequisite for the ordinary administration toolbox.

## License

This repository is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Robin Goerlach (SASD-GmbH).

The software is provided as is, without warranty. The license does not constitute operational approval, a security certification or a guarantee of suitability for production systems.

---

**Detect the fault. Establish administrative intent. Constrain the action. Verify the outcome. Preserve the evidence.**

## Experimental local CLI

The development branch now installs exactly one new command, `scr`. See [local CLI guide](docs/M3-SCR-CLI.md). No remote or apply command is exposed; historical toolbox CLI entries remain absent.
