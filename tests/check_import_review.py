"""Read-only import review inventory (X03/X11, SEC-05).

Scan the imported files and inactive references. Output only counts, paths,
line numbers and rule labels, never matched text or operational evidence.
A clean pattern scan is NOT a complete confidentiality or license review.
No application module, subprocess, native probe or network is invoked.
"""
import ast
from importlib import metadata
import ipaddress
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = {
    "private-key-header": re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    "github-token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    "aws-access-key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "slack-token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}\b"),
    "credential-url": re.compile(r"https?://[^/\s:@]+:[^/\s@]+@", re.I),
}
NOTICE = re.compile(r"\bSPDX-License-Identifier\s*:|\bcopyright\s*(?:\(c\)|©|\d{4})|"
                    r"\blicensed under (?:the )?|\bthird[- ]party (?:license|notice)", re.I)
# Broader review candidates are not treated as actual secrets. Report only
# source locations and category labels, never their matched values.
REVIEW_PATTERNS = {
    "credential-literal": re.compile(
        r"""\b(?:password|passwd|secret|token|api[_-]?key|credential|private[_-]?key|access[_-]?key)\b["']?\s*[:=]\s*["'][^"']{4,}["']""", re.I),
    "email-address": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "additional-notice": re.compile(
        r"\b(?:SPDX|copyright|licensed under|license:|licence:|all rights reserved|"
        r"permission is hereby granted|GPL|Apache License|BSD license|public domain|"
        r"derived from|adapted from|copied from)\b", re.I),
}
IPV4 = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
PRIVATE_NETS = tuple(ipaddress.ip_network(n) for n in
                     ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))


def review_candidates(text):
    findings = set()
    for number, line in enumerate(text.splitlines(), 1):
        for label, pattern in REVIEW_PATTERNS.items():
            if pattern.search(line):
                findings.add((number, label))
        for match in IPV4.finditer(line):
            try:
                address = ipaddress.ip_address(match.group())
            except ValueError:
                continue
            if any(address in net for net in PRIVATE_NETS):
                findings.add((number, "private-ipv4"))
            elif address.is_global and not address.is_multicast:
                findings.add((number, "global-ipv4"))
    return sorted(findings)


def dependency_notices():
    """Report metadata of declared test/runtime distributions, not contents."""
    # These are installed by the CI workflow, not bundled in the SCR wheel.
    # Dependency metadata may use either SPDX, license classifiers or text.
    for name in ("PyYAML", "ansible-core", "Jinja2", "MarkupSafe", "cryptography",
                 "packaging", "resolvelib", "setuptools", "pip", "cffi", "pycparser"):
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            if name in {"PyYAML", "ansible-core"}:
                raise
            print("DEPENDENCY NOTICE:", name, "not installed")
            continue
        meta = dist.metadata
        expr = meta.get("License-Expression")
        classifiers = [c for c in meta.get_all("Classifier", [])
                       if c.startswith("License ::")]
        license_text = (meta.get("License") or "").strip()
        # Do not dump arbitrary license text; long text needs separate review.
        label = expr or ("; ".join(classifiers) if classifiers else
                         license_text if len(license_text) <= 120 else "long license text")
        print("DEPENDENCY NOTICE:", meta["Name"], dist.version, label or "metadata unspecified")
        files = meta.get_all("License-File", [])
        print("DEPENDENCY LICENSE FILE COUNT:", meta["Name"], len(files))


DYNAMIC = frozenset({
    "__import__", "import_module", "spec_from_file_location", "exec_module",
    "load_module", "run_module", "run_path", "exec", "eval",
})
RESOURCE = frozenset({
    "read_bytes", "read_text", "with_name", "get_data", "get_resource_reader",
    "open_binary", "open_text",
})


def inspect_text(text):
    secrets, notices = [], []
    for line_no, line in enumerate(text.splitlines(), 1):
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(line):
                secrets.append((line_no, label))
        if NOTICE.search(line):
            notices.append(line_no)
    return secrets, notices


def inspect_python(text):
    """Report direct dynamic import/exec and resource lookup syntax.

    Attribute names can be unrelated methods. Aliases, generated/embedded
    code and indirect resource dependencies require separate review.
    """
    tree = ast.parse(text)
    dynamic, resources = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.id if isinstance(fn, ast.Name) else (
                fn.attr if isinstance(fn, ast.Attribute) else "")
            if name in DYNAMIC:
                dynamic.add((node.lineno, name))
            if name in RESOURCE:
                resources.add((node.lineno, name))
        elif isinstance(node, ast.Name) and node.id == "__file__":
            resources.add((node.lineno, "__file__"))
    return sorted(dynamic), sorted(resources)


class ReviewTests(unittest.TestCase):
    def test_notice_and_synthetic_secret(self):
        # Construct rather than embed a token resembling a real credential.
        hits, notices = inspect_text("Copyright (c) 2026 Example\n" + "ghp_" + "Z" * 24)
        self.assertEqual(hits, [(2, "github-token")])
        self.assertEqual(notices, [1])

    def test_redacted_output(self):
        fake = "https://example:demo@invalid.example"
        hits, _ = inspect_text(fake)
        self.assertEqual(hits, [(1, "credential-url")])
        self.assertNotIn(fake, repr(hits))

    def test_broader_review_candidates(self):
        results = review_candidates('password="example"\n10.1.2.3\n192.0.2.1\n8.8.8.8')
        self.assertEqual(results, [(1, "credential-literal"), (2, "private-ipv4"),
                                   (4, "global-ipv4")])

    def test_dynamic_and_source_resource(self):
        dynamic, resources = inspect_python(
            "import importlib\nimportlib.import_module(name)\nPath(__file__).with_name('a.py')")
        self.assertEqual(dynamic, [(2, "import_module")])
        self.assertEqual(resources, [(3, "__file__"), (3, "with_name")])


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ReviewTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    manifest = json.loads((ROOT / "docs/extraction-manifest.json").read_text(encoding="utf-8"))
    paths = {r["destination_path"] for r in manifest["entries"] if r["destination_path"]}
    paths.update(p.relative_to(ROOT).as_posix()
                 for p in (ROOT / "docs/reference").rglob("*.txt"))
    count = 0
    candidate_files = 0
    secret_hits = []
    notice_paths, dynamic_paths, resource_paths = [], [], []
    for relative in sorted(paths):
        path = ROOT / relative
        if not path.is_file() or path.is_symlink():
            raise SystemExit("Unexpected review input: " + relative)
        try:
            contents = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise SystemExit("Non-UTF-8 input requires manual review: " + relative)
        count += 1
        hits, notices = inspect_text(contents)
        candidates = review_candidates(contents)
        if candidates:
            candidate_files += 1
            print("CONTENT REVIEW:", relative, ",".join(f"{n}:{label}" for n, label in candidates))
        secret_hits.extend((relative, line, label) for line, label in hits)
        if notices:
            notice_paths.append(relative)
            print("NOTICE REVIEW:", relative, ",".join(map(str, notices)))
        if relative.startswith("src/") and relative.endswith(".py"):
            dynamic, resources = inspect_python(contents)
            if dynamic:
                dynamic_paths.append(relative)
                print("DYNAMIC REVIEW:", relative, ",".join(f"{line}:{name}" for line, name in dynamic))
            if resources:
                resource_paths.append(relative)
                print("RESOURCE REVIEW:", relative, ",".join(f"{line}:{name}" for line, name in resources))
    for relative, line, label in secret_hits:
        print("SENSITIVE REVIEW:", relative, line, label)
    print(f"Review inventory: {count} files; {len(notice_paths)} notice files; "
          f"{len(dynamic_paths)} dynamic syntax files; {len(resource_paths)} resource syntax files; "
          f"{len(secret_hits)} high-specificity sensitive pattern hits.")
    if secret_hits:
        raise SystemExit("Sensitive pattern matches require private review; no matched text emitted.")
    print(f"Broader content review: {candidate_files} candidate files; locations only.")
    dependency_notices()
    print("Pattern screening passed; no assertion of complete privacy/license or runtime closure.")


if __name__ == "__main__":
    main()
