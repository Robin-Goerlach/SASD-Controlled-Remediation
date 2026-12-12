"""Static explicit local symbol dependency audit (X03, NFR-03/06).

Inspect the whole retained source and test tree without importing application
modules. This checks declared bindings, not control-flow reachability or
the runtime existence of conditional bindings. It is intentionally not a
general Python type checker, call graph, or native resource audit.
"""
import ast
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def target_names(node):
    if isinstance(node, ast.Name):
        yield node.id
    elif isinstance(node, (ast.List, ast.Tuple)):
        for item in node.elts:
            yield from target_names(item)
    elif isinstance(node, ast.Starred):
        yield from target_names(node.value)


def module_bindings(body):
    """Names declared in module scope, including conditional statements.

    Do not descend into function/class bodies. Conditional bindings are
    candidates only; this deliberately cannot prove availability at runtime.
    """
    names = set()
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                names.update(target_names(target))
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.For, ast.AsyncFor)):
            names.update(target_names(node.target))
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                if item.optional_vars:
                    names.update(target_names(item.optional_vars))
        # Control flow at module scope can contain declarations.
        for attr in ("body", "orelse", "finalbody"):
            block = getattr(node, attr, None)
            if isinstance(block, list):
                names.update(module_bindings(block))
        for handler in getattr(node, "handlers", ()):
            if handler.name:
                names.add(handler.name)
            names.update(module_bindings(handler.body))
        for case in getattr(node, "cases", ()):
            names.update(module_bindings(case.body))
    return names


def audit(modules, packages):
    """Return explicit local from-import edges and unresolved references."""
    parsed = {name: ast.parse(source, filename=name) for name, source in modules.items()}
    bindings = {name: module_bindings(tree.body) for name, tree in parsed.items()}
    errors, edges = set(), set()
    for owner, tree in sorted(parsed.items()):
        package = owner if owner in packages else owner.rpartition(".")[0]
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom):
                continue
            if node.level:
                try:
                    name = importlib.util.resolve_name(
                        "." * node.level + (node.module or ""), package
                    )
                except ImportError:
                    errors.add((owner, node.lineno, "invalid relative import"))
                    continue
            else:
                name = node.module or ""
            if not (name == "sasd_admin" or name.startswith("sasd_admin.")
                    or name.startswith("test_")):
                continue
            if name not in parsed:
                errors.add((owner, node.lineno, "missing module " + name))
                continue
            for alias in node.names:
                symbol = alias.name
                edges.add((owner, name, symbol))
                if symbol == "*":
                    errors.add((owner, node.lineno, "wildcard import requires review: " + name))
                elif symbol not in bindings[name] and not (
                        name in packages and name + "." + symbol in parsed):
                    errors.add((owner, node.lineno, "unresolved binding " + name + "." + symbol))
    return sorted(edges), sorted(errors)


class SymbolTests(unittest.TestCase):
    def test_module_and_function_import(self):
        edges, errors = audit({
            "sasd_admin": "",
            "sasd_admin.a": "from . import b\ndef f():\n    from .b import value",
            "sasd_admin.b": "value = 1",
        }, {"sasd_admin"})
        self.assertEqual(len(edges), 2)
        self.assertEqual(errors, [])

    def test_missing_symbol(self):
        _, errors = audit({
            "sasd_admin": "",
            "sasd_admin.a": "from .b import missing",
            "sasd_admin.b": "def f():\n    missing = 1",
        }, {"sasd_admin"})
        self.assertEqual(len(errors), 1)
        self.assertIn("unresolved binding", errors[0][2])

    def test_reexport_and_conditional_binding(self):
        _, errors = audit({
            "sasd_admin": "",
            "sasd_admin.a": "from .b import exported, maybe",
            "sasd_admin.b": "from os import path as exported\nif True:\n    maybe = 1",
        }, {"sasd_admin"})
        self.assertEqual(errors, [])

    def test_wildcard_requires_review(self):
        _, errors = audit({
            "sasd_admin": "", "sasd_admin.a": "from .b import *",
            "sasd_admin.b": "value = 1",
        }, {"sasd_admin"})
        self.assertEqual(len(errors), 1)

    def test_missing_test_module(self):
        _, errors = audit({"test_a": "from test_missing import fixture"}, set())
        self.assertEqual(len(errors), 1)


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SymbolTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    modules, packages = {}, set()
    for path in sorted((ROOT / "src").rglob("*.py")):
        name = ".".join(path.relative_to(ROOT / "src").with_suffix("").parts)
        if name.endswith(".__init__"):
            name = name[:-len(".__init__")]
            packages.add(name)
        modules[name] = path.read_bytes()
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        modules[path.stem] = path.read_bytes()
    edges, errors = audit(modules, packages)
    if errors:
        raise SystemExit("\n".join(f"{owner}:{line}: {error}" for owner, line, error in errors))
    print(f"Checked {len(edges)} distinct explicit local symbol edges across {len(modules)} modules.")
    # Opt-in graph export, not generated public output by default.
    # This contains source identifiers only, never runtime evidence.
    import sys
    if len(sys.argv) == 2:
        Path(sys.argv[1]).write_text(json.dumps(edges, indent=2) + "\n", encoding="utf-8")
    print("Explicit local from-import bindings resolved; conditional/runtime closure not proven.")


if __name__ == "__main__":
    main()
