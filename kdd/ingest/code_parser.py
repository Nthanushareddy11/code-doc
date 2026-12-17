"""Code ingestion.

Python sources are parsed with the stdlib `ast` module into CodeEntity records.
Configuration files are read into a GroundTruth object, which is the fact base
the Code Drift Agent verifies documentation claims against.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path

from ..models import CodeEntity, EntityKind
from .repo import RepoSnapshot

# tomllib is standard library from Python 3.11. On older interpreters fall back
# to the tomli backport, and if neither is present degrade gracefully: only
# pyproject.toml parsing is lost, and requirements.txt still supplies
# dependency ground truth.
try:
    import tomllib as _toml
except ModuleNotFoundError:  # pragma: no cover - depends on interpreter
    try:
        import tomli as _toml  # type: ignore[no-redef]
    except ModuleNotFoundError:
        _toml = None  # type: ignore[assignment]

# "flask>=2.0", "requests==2.31.0", "numpy ~= 1.26"
_REQ_LINE = re.compile(
    r"^\s*(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)\s*"
    r"(?P<op>[<>=!~]{1,2})?\s*(?P<version>[0-9][0-9A-Za-z.*+!-]*)?"
)
_ENV_ASSIGN = re.compile(r"^\s*(?P<key>[A-Z][A-Z0-9_]{2,})\s*=")
_ENV_LOOKUP = re.compile(
    r"""(?:os\.environ(?:\.get)?\s*[\(\[]|getenv\s*\()\s*["'](?P<key>[A-Z0-9_]+)["']"""
)


def _norm_pkg(name: str) -> str:
    return name.lower().replace("_", "-").strip()


@dataclass
class GroundTruth:
    """Verifiable facts about the repository as it currently stands."""

    dependencies: dict[str, str] = field(default_factory=dict)   # name -> version spec
    env_keys: set[str] = field(default_factory=set)
    symbols: dict[str, list[str]] = field(default_factory=dict)  # name -> entity ids
    modules: set[str] = field(default_factory=set)               # dotted module names
    files: set[str] = field(default_factory=set)
    commands: set[str] = field(default_factory=set)              # make targets, scripts
    # True when the repository declares configuration explicitly (.env.example,
    # docker-compose). Without one, a missing key proves nothing.
    has_env_manifest: bool = False

    def has_dependency(self, name: str) -> bool:
        return _norm_pkg(name) in self.dependencies

    def dependency_spec(self, name: str) -> str | None:
        return self.dependencies.get(_norm_pkg(name))

    def has_symbol(self, name: str) -> bool:
        return name in self.symbols

    def has_module(self, dotted: str) -> bool:
        return dotted in self.modules


# --------------------------------------------------------------------------
# Python source -> CodeEntity
# --------------------------------------------------------------------------

def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    parts: list[str] = []
    a = node.args
    positional = list(a.posonlyargs) + list(a.args)
    defaults_offset = len(positional) - len(a.defaults)
    for i, arg in enumerate(positional):
        s = arg.arg
        annotated = arg.annotation is not None
        if annotated:
            s += ": " + ast.unparse(arg.annotation)
        if i >= defaults_offset:
            # PEP 8: spaces around "=" only when the parameter is annotated.
            joiner = " = " if annotated else "="
            s += joiner + ast.unparse(a.defaults[i - defaults_offset])
        parts.append(s)
    if a.vararg:
        parts.append("*" + a.vararg.arg)
    elif a.kwonlyargs:
        parts.append("*")
    for arg, dflt in zip(a.kwonlyargs, a.kw_defaults):
        s = arg.arg
        annotated = arg.annotation is not None
        if annotated:
            s += ": " + ast.unparse(arg.annotation)
        if dflt is not None:
            s += (" = " if annotated else "=") + ast.unparse(dflt)
        parts.append(s)
    if a.kwarg:
        parts.append("**" + a.kwarg.arg)
    sig = f"{node.name}({', '.join(parts)})"
    if node.returns is not None:
        sig += " -> " + ast.unparse(node.returns)
    return sig


def _called_names(node: ast.AST) -> list[str]:
    names: list[str] = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            fn = sub.func
            if isinstance(fn, ast.Name):
                names.append(fn.id)
            elif isinstance(fn, ast.Attribute):
                names.append(fn.attr)
    return sorted(set(names))


def _imported(tree: ast.Module) -> list[str]:
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.extend(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.append(node.module.split(".")[0])
    return sorted(set(out))


def _module_name(rel_path: str) -> str:
    p = Path(rel_path).with_suffix("")
    parts = [x for x in p.parts if x != "__init__"]
    return ".".join(parts)


def parse_python_file(rel_path: str, source: str) -> list[CodeEntity]:
    """Return one MODULE entity plus one entity per class, function and method."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []

    mod = _module_name(rel_path)
    imports = _imported(tree)
    lines = source.count("\n") + 1
    entities: list[CodeEntity] = [
        CodeEntity(
            id=rel_path,
            kind=EntityKind.MODULE,
            name=Path(rel_path).stem,
            qualname=mod,
            path=rel_path,
            line_start=1,
            line_end=lines,
            docstring=ast.get_docstring(tree),
            imports=imports,
        )
    ]

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                kind = EntityKind.METHOD if prefix else EntityKind.FUNCTION
                qual = f"{mod}.{prefix}{child.name}" if mod else f"{prefix}{child.name}"
                entities.append(
                    CodeEntity(
                        id=f"{rel_path}::{prefix}{child.name}",
                        kind=kind,
                        name=child.name,
                        qualname=qual,
                        path=rel_path,
                        line_start=child.lineno,
                        line_end=getattr(child, "end_lineno", child.lineno) or child.lineno,
                        signature=_signature(child),
                        docstring=ast.get_docstring(child),
                        calls=_called_names(child),
                    )
                )
                visit(child, prefix + child.name + ".")
            elif isinstance(child, ast.ClassDef):
                qual = f"{mod}.{prefix}{child.name}" if mod else f"{prefix}{child.name}"
                entities.append(
                    CodeEntity(
                        id=f"{rel_path}::{prefix}{child.name}",
                        kind=EntityKind.CLASS,
                        name=child.name,
                        qualname=qual,
                        path=rel_path,
                        line_start=child.lineno,
                        line_end=getattr(child, "end_lineno", child.lineno) or child.lineno,
                        signature=f"class {child.name}",
                        docstring=ast.get_docstring(child),
                    )
                )
                visit(child, prefix + child.name + ".")

    visit(tree, "")
    return entities


# --------------------------------------------------------------------------
# Configuration files -> GroundTruth
# --------------------------------------------------------------------------

def _parse_requirements(text: str, gt: GroundTruth) -> None:
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if not line or line.startswith("-"):
            continue
        line = line.split(";")[0].split("[")[0]
        m = _REQ_LINE.match(line)
        if not m or not m.group("name"):
            continue
        spec = ""
        if m.group("op") and m.group("version"):
            spec = m.group("op") + m.group("version")
        gt.dependencies[_norm_pkg(m.group("name"))] = spec


def _parse_pyproject(text: str, gt: GroundTruth) -> None:
    if _toml is None:
        return
    try:
        data = _toml.loads(text)
    except Exception:
        return
    project = data.get("project", {})
    for dep in project.get("dependencies", []) or []:
        _parse_requirements(str(dep), gt)
    for group in (project.get("optional-dependencies", {}) or {}).values():
        for dep in group or []:
            _parse_requirements(str(dep), gt)
    poetry = data.get("tool", {}).get("poetry", {})
    for name, spec in (poetry.get("dependencies", {}) or {}).items():
        if name.lower() == "python":
            continue
        gt.dependencies[_norm_pkg(name)] = spec if isinstance(spec, str) else ""


def _parse_env_example(text: str, gt: GroundTruth) -> None:
    for line in text.splitlines():
        m = _ENV_ASSIGN.match(line)
        if m:
            gt.env_keys.add(m.group("key"))


def _parse_makefile(text: str, gt: GroundTruth) -> None:
    for line in text.splitlines():
        if line.startswith("\t") or line.startswith(" ") or ":" not in line:
            continue
        target = line.split(":", 1)[0].strip()
        if target and not target.startswith(".") and " " not in target:
            gt.commands.add(target)


def _parse_compose(text: str, gt: GroundTruth) -> None:
    for line in text.splitlines():
        stripped = line.strip().lstrip("- ")
        m = _ENV_ASSIGN.match(stripped)
        if m:
            gt.env_keys.add(m.group("key"))


def build_ground_truth(
    snap: RepoSnapshot, entities: list[CodeEntity]
) -> GroundTruth:
    """Collect the verifiable fact base from config files and parsed code."""
    gt = GroundTruth(files=set(snap.code_files) | set(snap.doc_files) | set(snap.config_files))

    for rel in snap.config_files:
        text = snap.read(rel)
        name = Path(rel).name
        if name.startswith("requirements"):
            _parse_requirements(text, gt)
        elif name == "pyproject.toml":
            _parse_pyproject(text, gt)
        elif name == ".env.example":
            _parse_env_example(text, gt)
            gt.has_env_manifest = True
        elif name == "Makefile":
            _parse_makefile(text, gt)
        elif name.startswith("docker-compose"):
            _parse_compose(text, gt)
            gt.has_env_manifest = True
        elif name == "setup.py":
            _parse_requirements(text, gt)  # best effort on install_requires lines

    # Environment keys actually read by the code are also ground truth.
    for rel in snap.code_files:
        for m in _ENV_LOOKUP.finditer(snap.read(rel)):
            gt.env_keys.add(m.group("key"))

    for e in entities:
        if e.kind is EntityKind.MODULE:
            if e.qualname:
                gt.modules.add(e.qualname)
        else:
            gt.symbols.setdefault(e.name, []).append(e.id)

    # Top-level imports count as available dependencies even without a manifest.
    for e in entities:
        for imp in e.imports:
            gt.dependencies.setdefault(_norm_pkg(imp), "")

    return gt


def ingest_code(snap: RepoSnapshot) -> tuple[list[CodeEntity], GroundTruth]:
    """Parse every Python file, attach git metadata, and build ground truth."""
    entities: list[CodeEntity] = []
    for rel in snap.code_files:
        parsed = parse_python_file(rel, snap.read(rel))
        fh = snap.file_history(rel)
        for e in parsed:
            e.last_modified = fh.last_modified
            e.commit_count = fh.commits
        entities.extend(parsed)
    return entities, build_ground_truth(snap, entities)
