"""Check the staged source snapshot and its explicit Python import closure.

No upstream fetch, imports of application code, target contact or privilege.
This is a baseline-only gate; intentional later source changes require a
reviewed manifest revision recording original and new blob identities.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "docs/extraction-manifest.json").read_text(encoding="utf-8"))
records = manifest["entries"]
assert len(records) == manifest["analysis"]["source_files"]
assert len({r["source_path"] for r in records}) == len(records)
staged = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
index = {}
for row in staged.split(b"\0"):
    if not row:
        continue
    metadata, path = row.decode("utf-8").split("\t", 1)
    mode, blob, stage = metadata.split()
    assert stage == "0", path
    index[path] = (mode, blob)
copied = []
for record in records:
    relative = record["destination_path"]
    if relative is None:
        assert record["classification"] in {"stay", "reference-only", "shared-interface", "unresolved"}
        continue
    assert record["classification"] in {"extract", "temporary-vendored-dependency"}
    assert relative == record["source_path"].removeprefix("ansible-toolbox/"), relative
    path = ROOT / relative
    assert path.is_file() and not path.is_symlink(), relative
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data,
                        usedforsecurity=False).hexdigest()
    assert blob == record["source_blob"] == record["destination_blob"], relative
    assert index[relative] == (record["mode"], blob), relative
    copied.append(relative)

assert len(copied) == len(set(copied))
print(f"Verified {len(copied)} imported source blobs and Git modes.")

# AST check of local Python module names, including function-local imports
# and literal import_module calls. This does not claim complete runtime
# symbol/resource closure, dynamic data-driven imports or native support.
modules = set()
for path in (ROOT / "src").rglob("*.py"):
    name = ".".join(path.relative_to(ROOT / "src").with_suffix("").parts)
    if name.endswith(".__init__"):
        name = name[:-len(".__init__")]
    modules.add(name)
test_modules = {p.stem for p in (ROOT / "tests").glob("test_*.py")}
missing = set()
checked = 0


def check(name, path):
    if name == "sasd_admin" or name.startswith("sasd_admin."):
        if name not in modules:
            missing.add((str(path.relative_to(ROOT)), name))
    elif name.startswith("test_") and name not in test_modules:
        missing.add((str(path.relative_to(ROOT)), name))


for path in [*(ROOT / "src").rglob("*.py"), *(ROOT / "tests").glob("test_*.py")]:
    tree = ast.parse(path.read_bytes(), filename=str(path))
    package = ".".join(path.parent.relative_to(ROOT / "src").parts) if ROOT / "src" in path.parents else None
    checked += 1
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                check(alias.name, path)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                assert package, path
                name = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
            else:
                name = node.module or ""
            check(name, path)
            if name in {"sasd_admin", "sasd_admin.callbacks"}:
                for alias in node.names:
                    if alias.name not in {"__version__", "*"}:
                        check(name + "." + alias.name, path)
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            fn = node.func
            if (isinstance(fn, ast.Name) and fn.id in {"__import__", "import_module"}
                    or isinstance(fn, ast.Attribute) and fn.attr == "import_module"):
                if isinstance(node.args[0].value, str):
                    check(node.args[0].value, path)
assert not missing, sorted(missing)
print(f"Explicit local import names checked in {checked} Python files.")
