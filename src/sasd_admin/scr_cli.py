"""SCR's experimental local-only command-line entry (M3.4).

Explicit command allowlist. No arbitrary module forwarding, target probe,
policy provisioning, installation, privileged action or apply command.
"""
import argparse
from importlib.metadata import PackageNotFoundError, version

DISTRIBUTION = "sasd-controlled-remediation"


def build_parser():
    """Help/introspection is local and does not import operational modules."""
    parser = argparse.ArgumentParser(
        prog="scr", allow_abbrev=False,
        description="SASD Controlled Remediation — experimental local development tools.",
        epilog="No target connection, privilege provisioning or remediation is enabled.")
    try:
        release = version(DISTRIBUTION)
    except PackageNotFoundError:
        release = "development checkout (not installed)"
    parser.add_argument("--version", action="version", version=f"SCR {release}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("preview", "Validate one JSON request from stdin against local inventory and catalog."),
        ("policy-check", "Additionally evaluate the fixed local controller policy."),
        ("transport-preview", "Additionally inspect temporary pinned transport files; no SSH."),
    ):
        command = commands.add_parser(name, help=description, description=description,
                                      allow_abbrev=False)
        command.add_argument("--source-root", required=True, help="Absolute reviewed checkout")
        command.add_argument("--inventory", required=True, help="Absolute private YAML inventory")
    artifact = commands.add_parser("build-review-artifact", allow_abbrev=False,
                                   help="Create one local H05 Bookworm review ZIP; no installation.")
    artifact.add_argument("--source-root", required=True, help="Absolute reviewed checkout")
    artifact.add_argument("--output", required=True, help="New absolute staging ZIP path")
    doctor = commands.add_parser("doctor", allow_abbrev=False,
                                 help="Inspect local installation prerequisites; never repair or contact a target.")
    doctor.add_argument("--source-root", help="Optional absolute reviewed checkout")
    doctor.add_argument("--check-policy", action="store_true", help="Explicitly inspect fixed local controller policy")
    return parser


def main(argv=None):
    """Delegate only fixed modes to the already-tested local implementations."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        if args.check_policy and args.source_root is None:
            parser.error("doctor --check-policy requires --source-root")
        from . import scr_doctor
        return scr_doctor.main(source_root=args.source_root, check_policy=args.check_policy)
    common = ["--source-root=" + args.source_root]
    if args.command == "build-review-artifact":
        from . import scr_h05_artifact
        return scr_h05_artifact.main(common + ["--output=" + args.output])

    from . import scr_preview
    common.append("--inventory=" + args.inventory)
    if args.command in ("policy-check", "transport-preview"):
        common.append("--check-policy")
    if args.command == "transport-preview":
        common.append("--prepare-transport")
    return scr_preview.main(common)


if __name__ == "__main__":
    raise SystemExit(main())
