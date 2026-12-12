# Security policy

SASD Controlled Remediation (SCR) is an experimental Linux recovery
project. This document describes the security model, current release
status and intended reporting process. It is not a security certification,
a deployment guide or authority to run privileged operations.

## Supported versions and current status

| Version / artifact | Status |
| --- | --- |
| SCR production releases | None |
| SCR main at initial documentation | Foundation only; no imported runtime |
| SCR import branch | Experimental staged source; initial independent CI passed; no native release; review pending |
| Upstream toolbox 0.36.5 | Experimental source prototype, frozen for extraction; no production native apply |
| Future SCR lab artifacts | Only exact reviewed profile/commit/artifact; no implicit production support |

No supported production version or guaranteed security maintenance
period exists yet. The future supported-version matrix, security
update policy and upgrade procedure must be established before
operational release. Source CI success does not imply a safe target
installation. Do not enable old or new experimental mutation paths.

## Reporting a vulnerability

Please report suspected security vulnerabilities privately to the
repository maintainer. If GitHub private vulnerability reporting is
enabled, use the repository's **Security → Report a vulnerability**
facility. If that option is unavailable, seek a verified private
contact with the maintainer; do not publish sensitive details in a
public issue merely to obtain contact. This document does not assert
that private reporting has already been enabled or designate an
unverified email address.

For ordinary non-sensitive bugs, use the repository issue tracker.
For a security report, provide the exact affected commit/artifact,
operation/profile, environment, assumptions and observed behavior,
expected boundary, impact and a minimal safe reproduction using
synthetic data or a disposable system. Redact host names, private
addresses, credentials, actual policies, raw logs, attempt IDs and
live incident evidence. Do not send secrets as proof.

Do not test against systems you do not own or lack explicit
authorization to assess. Do not execute experimental privileged
helpers on production hosts, alter unrelated resources or bypass
a native deny gate to demonstrate impact. Coordinate disclosure
with the maintainer; no fixed response or patch timeline is promised.
A formal disclosure contact and supported release process remain
open decisions (D13 in the roadmap).

The proposed maintainer process is: acknowledge and triage privately,
reproduce with bounded synthetic/disposable evidence, assess affected
profiles and versions, preserve evidence and temporarily deny impacted
operations if appropriate, develop a focused fix with regression
tests, review packaging/digests, communicate mitigations and coordinate
public disclosure after review. Do not expose exploit details,
customer data or private evidence in public CI or issues. No claim
that this process is already staffed or automated.

## 1. Security objectives and trust assumptions

SCR seeks to limit a corrective operation to a known action, exact
resource and explicit administrative authority, with current evidence,
bounded execution and independent outcome accounting.

Trusted components in a future accepted deployment include the
administrator/policy authority, kernel, OS identity and filesystem
mechanisms, verified target identity, trusted installation path and
reviewed helper/runtime dependencies. A controller request is not
target authority; a monitor is not a trusted privilege issuer.
The public repository, external events, user-supplied data and native
outputs are not blindly trusted.

The model does not protect against a fully compromised root, kernel,
hypervisor, trusted administrator or malicious underlying storage.
A malicious controller may still cause legitimate read-only effects
or denial of service within allowed privileges. Stronger attestation,
hardware trust and distributed adversarial coordination are not
implemented or assumed. SCR is not a security boundary in place
of OS access controls.

## 2. Threat model

| ID | Threat | Intended mitigation | Residual limitation / acceptance |
| --- | --- | --- | --- |
| TH-01 | Forged or stale monitoring request | Exact typed operation, explicit target, fresh evidence, independent grants | Alert correctness not guaranteed; caller may request unnecessary work |
| TH-02 | Wrong host or account / SSH interception | Independent host key onboarding, exact pin, delegated local identity and revalidation | Pinned host compromise/administrator key management outside proof |
| TH-03 | Privilege expansion or argument injection | Fixed helper entry, validated args, no shell/passthrough, isolated interpreter, least privilege | Native parser and installed code still require review |
| TH-04 | Policy tampering or expired intent | Trusted root-owned files, strict bounded schema, clock/window and repeat checks | Wall-clock manipulation and external privileged writers remain risks |
| TH-05 | Deliberate stop / incident isolation | Explicit desired state, stop disposition and positive current clear hold | Old H14 check not coordinated yet; external actor race remains |
| TH-06 | Path traversal, symlink/hardlink, mount or inode substitution | Fixed scopes, nofollow/trusted dirfd and metadata checks, identity bracketing | TOCTOU and unsupported layout/native side effects need profile review |
| TH-07 | Concurrent native transaction or competing SASD request | Cooperative lock and durable reservation; actual native lock protocol separately required | Marker absence is not lock acquisition; administrators may not cooperate |
| TH-08 | Interrupted attempt, disk-full, crash, replay or rollback | Exclusive synced records, boot/clock checks, preserve partial state, no refund | Storage durability and VM rollback/external root need actual acceptance |
| TH-09 | Forged success, stale PID/socket, unrelated positive condition | Strict decoder, independent baseline/postcheck, identity and multi-round evidence | Selected observations are not causal proof or continuous availability |
| TH-10 | Evidence/data loss from broad recovery | Explicit protected scope, retention/incident review and negative tests | Metadata comparison is not complete byte integrity |
| TH-11 | Exhaustion by huge outputs, graphs, scans or hangs | Bounded parsing, traversal, output and deadlines | Kernel I/O and remote termination may exceed cooperative budgets |
| TH-12 | Dependency/supply-chain substitution or accidental artifact drift | Reviewed pinned source/artifact inputs, deterministic build, least-privilege CI | Digest alone is not signature, attestation or source trust |
| TH-13 | Public leak during import, test or reporting | Content/history review, inert fixtures, output minimization, private evidence | Secret scanner not proof of absence; review all published data |

Trace mitigation requirements to SEC-01–07, relevant FR/NFR in
[REQUIREMENTS.md](docs/REQUIREMENTS.md), and T01–T14 in
[ROADMAP.md](docs/ROADMAP.md). Open mitigations remain release
blockers for the relevant profile. No security property should be
claimed from a test of a different distribution or operation.

## 3. Identity, privilege and policy

Use one explicit target per request. Independently confirm the
SSH identity via an approved trusted channel and retain exact
host-key matching. Do not auto-accept changed host keys or treat
ordinary known_hosts success as equivalent to the required pin.
Check the target local account/UID and operation policy, not just
controller assertions or caller-supplied environment.

Separate privileges for controller and target. A future target
helper is installed through an administrator-reviewed, trusted
process and exposes only its exact operation. Inherited check-only
helpers are designed with fixed executable paths, exact arguments,
administrator-owned files and isolated interpreter mode. No
general Python, shell, unrestricted sudo, broad Ansible become or
implicit escalation is acceptable. A writable checkout must not
be executed as root. No automated sudoers or policy provisioning
in extraction or default CI. The actual command, owner, mode,
environment, dependencies and privilege rule must be accepted
before lab installation.

Grants must be explicit, bounded and current. Controller and target
constraints are intersected. Missing, invalid, stale or mismatched
evidence denies. Approval is not a caller-controlled boolean,
digest, request ID, successful check or review reference. Neither
the controller nor a monitoring request may mint additional
target authority.

In the inherited service model, missing clearance and any non-clear
hold block; expiry of a non-clear hold does not release it.
A reviewed restart disposition and current matching clear record
are additional prerequisites, not sufficient authorization. A
security-isolated or intentionally stopped service must not be
reactivated because it is enabled or a monitor reports downtime.
Common H14/activation enforcement and a hold-update protocol are
open gates before native start. Do not use old H14 logic as a bypass.

## 4. Safe execution, persistence and verification

No native apply path is currently approved. Any future released
operation requires exact accepted profile and separate authorization
of the target, operation and deployment. Use a fixed adapter with
bounded inputs and reviewed native semantics; no generic command
fallback, arbitrary paths/unit names or broadening of cleanup
scope on failure.

A cooperative flock coordinates only participating SCR processes
in its specific domain. Native package managers and systemd can
operate independently. The native lock lifetime, side effects,
external actor behavior and lock order must be understood and
tested. Do not remove lock markers to make progress.

Reserve an attempt before mutation and maintain durable accounting
with trusted state paths. The current one-shot profiles never
automatically replenish their budget. Retain malformed/partial
records and missing completion as blocking/uncertain evidence.
A process exit, timeout, reboot, fsync failure or successful
selected observation does not authorize retry. Keep state history
through upgrades and uninstall; no silent reset. VM snapshots
and external root actions can invalidate persistence assumptions;
do not claim rollback resistance without an accepted design.

The postcheck must measure independent state/function, bind the
appropriate identity and distinguish unavailable data from an
unmet condition. No successful repair claim from the native
return code alone, positive observations alone or user-supplied
receipt. Preserve uncertainty if action may have occurred but
evidence is incomplete. Do not expose private attempt IDs to
external callers or treat them as authority. Cooperative deadlines
are not hard preemption; report unknown if termination cannot
be established.

Evidence preservation is a requirement, not an optional logging
feature. No generic removal of logs, user data, backups, databases,
integrity baselines or recovery material. For H15 the exact synthetic
fixture and incident/retention review are mandatory; no arbitrary
signal or deletion of real evidence. For package cache work,
package-only scope, recoverability and effective native settings
must be established; protected metadata comparisons do not prove
complete integrity. Unsupported layout blocks; do not alter
production mounts or security configuration to make checks pass.

## 5. Public repository and data handling

This repository is public. Do not commit credentials, private SSH
keys, real host inventories, real grants/holds, machine identifiers,
incident logs, captured process arguments, raw native diagnostics,
private attempt records or confidential organization details.
Use synthetic examples with no authority (null grant, expired
non-clear hold, documentation-only placeholders). Inspect proposed
import files, executable scripts, generated artifacts and any
history to be transferred. A file being present upstream is not
automatic permission to republish it.

Keep actual lab evidence in a separately approved private location,
using least access and appropriate retention. Public reports may
include sanitized test results, commit and artifact digests,
supported environment versions and opaque non-sensitive references.
Do not publish actual policy references or identify a private host
through a combination of otherwise harmless fields. Avoid verbose
raw stderr/stdout on security-sensitive failures. Do not log
secret-bearing argv or environment. Future operational retention,
redaction and access policies need review; no central evidence
database is assumed.

If a secret or private data is accidentally committed, stop further
publication, notify the maintainer privately, treat exposed secrets
as potentially compromised and arrange rotation/revocation. History
rewriting, deletion and incident response require explicit maintainer
coordination; do not silently rewrite the source or destroy
investigation evidence. Removing a public file does not guarantee
removal from clones, forks or caches.

## 6. Supply chain, CI and release

Preserve the original MIT copyright and review third-party licenses.
Pin extraction to the exact source SHA and record per-file hashes
and transformations. Keep source import and behavior changes in
separate commits. Review dependencies, native tools and helper
bundle closure. Do not accept mutable branches as implicit trusted
dependencies. Review artifact identity and provenance; a matching
SHA-256 establishes consistency with expected bytes, not a signature
or full process attestation.

Default CI must be unprivileged and use disposable synthetic data,
read-only token permissions where sufficient, reviewed pinned
actions and no production credentials or network targets. Review
scripts before executing them. Keep default test suites free of
actual sudo installation, system mutation and real target access.
Unexpected test skips or changed helper bytes are reported and
reviewed, not silently normalized.

Before an operation is released, record actual target environment,
approved artifact/privilege boundary, native concurrency and deadline
behavior, negative tests, independent pre/postconditions, protected
state, crash/rollback recovery, installation/upgrade/uninstall,
operator escalation and residual risk. Each operation/provider/
layout combination is accepted separately. A security fix or
successful CI does not automatically reopen a release gate.
Native execution remains denied until an explicit reviewed decision.

See [architecture](docs/ARCHITECTURE.md), [requirements](docs/REQUIREMENTS.md),
[extraction plan](docs/EXTRACTION-PLAN.md) and
[roadmap](docs/ROADMAP.md) for the corresponding engineering and
acceptance controls.
