"""Static standalone helper import closure (X03/X04, SEC-07).

Inspect the exact source member sets independently of Python's installed
packages. Never import or execute a target helper. This conservative check
is not a general dynamic dependency analyzer or native acceptance test.
"""
import ast
import importlib.util
from pathlib import Path
import sys
import unittest

from check_helper_parity import PROFILES, ROOT, PACKAGE


def validate_imports(sources, *, standalone=False):
    """Return deterministic diagnostics for missing or unreviewed imports.

    sources maps fully qualified module names to source bytes or strings.
    For the standalone script no local package imports are permitted.
    The CI interpreter's stdlib list is not a target support guarantee.
    """
    parsed = {name: ast.parse(data, filename=name) for name, data in sources.items()}
    errors = set()

    def report(owner, node, reason):
        errors.add(f"{owner}:{node.lineno}: {reason}")

    def check(owner, node, name):
        if name == "sasd_admin" or name.startswith("sasd_admin."):
            if standalone or name not in parsed:
                report(owner, node, f"missing local module {name}")
        elif name.split(".")[0] not in sys.stdlib_module_names:
            report(owner, node, f"non-stdlib module {name}")

    for owner, tree in sorted(parsed.items()):
        package = owner.rpartition(".")[0]
        if owner == "sasd_admin":
            package = owner
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    check(owner, node, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    if standalone or not package:
                        report(owner, node, "relative import in standalone script")
                        continue
                    try:
                        name = importlib.util.resolve_name(
                            "." * node.level + (node.module or ""), package
                        )
                    except ImportError:
                        report(owner, node, "relative import outside package")
                        continue
                else:
                    name = node.module or ""
                check(owner, node, name)
                if name == "sasd_admin":
                    for alias in node.names:
                        if alias.name != "__version__":
                            check(owner, node, name + "." + alias.name)
            # Explicitly flag direct dynamic loading and execution constructs.
            # Aliases, reflection or data-driven loads can escape this check;
            # source review remains necessary.
            elif isinstance(node, ast.Call):
                fn = node.func
                called = fn.id if isinstance(fn, ast.Name) else (
                    fn.attr if isinstance(fn, ast.Attribute) else ""
                )
                if called in {
                    "__import__", "import_module", "spec_from_file_location",
                    "exec_module", "load_module", "run_module", "run_path",
                    "exec", "eval",
                }:
                    report(owner, node, f"unreviewed dynamic execution/import: {called}")
    return sorted(errors)


def profile_sources(folder, members, entry, version):
    """Construct the exact source-member map specified by the parity contract."""
    result = {
        "sasd_admin": f'__version__ = "{version}"\n',
        "__main__": f"from sasd_admin.{entry} import main\nraise SystemExit(main())\n",
    }
    result.update({
        f"sasd_admin.{name}": (folder / f"{name}.py").read_bytes()
        for name in members
    })
    return result


class ClosureTests(unittest.TestCase):
    def test_local_and_stdlib_allowed(self):
        self.assertEqual(validate_imports({
            "sasd_admin": "",
            "sasd_admin.a": "from . import b\nfrom .b import value\nimport os",
            "sasd_admin.b": "value = 1",
        }), [])

    def test_omitted_module_even_when_installed_elsewhere(self):
        errors = validate_imports({
            "sasd_admin": "", "sasd_admin.a": "from . import missing"
        })
        self.assertTrue(any("missing local module sasd_admin.missing" in e for e in errors))

    def test_function_local_import_and_external_dependency(self):
        errors = validate_imports({
            "sasd_admin": "",
            "sasd_admin.a": "def f():\n    import yaml\n    from .missing import x",
        })
        self.assertEqual(len(errors), 2)

    def test_standalone_relative_import_rejected(self):
        self.assertTrue(validate_imports({"__main__": "from . import a"}, standalone=True))

    def test_dynamic_loading_rejected(self):
        errors = validate_imports({"__main__": "import importlib\nimportlib.import_module('os')"})
        self.assertEqual(len(errors), 1)

    def test_outside_package_rejected(self):
        self.assertTrue(validate_imports({"sasd_admin.a": "from .. import other"}))


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ClosureTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    folder = ROOT / PACKAGE
    profiles = {"apt_target": ({"__main__": (folder / "apt_target.py").read_bytes()}, True)}
    profiles.update({
        name: (profile_sources(folder, members, entry, version), False)
        for name, (version, entry, members) in PROFILES.items()
    })
    for name, (sources, standalone) in profiles.items():
        errors = validate_imports(sources, standalone=standalone)
        if errors:
            raise SystemExit("\n".join(f"{name}: {e}" for e in errors))
        print(f"{name}: {len(sources)} source members, explicit import closure passed")
    print("Six standalone profiles checked without executing target helpers.")


if __name__ == "__main__":
    main()
