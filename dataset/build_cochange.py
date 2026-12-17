"""KDD-CoChange: a co-change dataset built on the CUP2 labelling protocol.

Liu et al. (IEEE TSE 49(1), 2023) construct the largest dataset for just-in-time
obsolete comment detection by a simple, powerful rule:

    Given a code change and an associated comment, the sample is POSITIVE if the
    comment was changed in that same commit (it was obsolete and the developer
    fixed it), and NEGATIVE if the comment was left unchanged.

That rule is what makes 4.2 million labelled samples possible. Their labels come
entirely from version history: no annotator, no detector, no heuristic about
what "stale" means.

This module lifts that protocol from *method comments* to *repository
documentation*, which is the level this project works at:

    Given a commit that modifies code file C, and a documentation file D that
    references C, the instance is POSITIVE if D was modified in the same commit
    (the documentation needed updating and the developer updated it), and
    NEGATIVE if D was left untouched.

Two properties carry over from CUP2 and are worth stating plainly:

  * The negatives are noisy. Liu et al. acknowledge the same thing: some
    negatives are cases where the documentation *should* have been updated and
    simply was not. They report 97% of comment changes happen in the same
    revision as the code (Fluri et al.), and manually checked 200 samples
    without finding a mislabel, so they treat the noise as minimal. The same
    caveat and the same mitigation apply here.

  * The classes are imbalanced. CUP2 reports roughly 1 positive to 38
    negatives. They tried balanced training, balanced batch sampling and focal
    loss (their Section 8.2); none improved F1 over training on the raw
    distribution. That result is worth knowing before "fixing" the imbalance.

Usage:
    python dataset/build_cochange.py --repos /tmp/real/* --out dataset/cochange
"""

from __future__ import annotations

import argparse
import ast
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.ingest.doc_parser import extract_references, mask_code_blocks  # noqa: E402
from kdd.ingest.repo import is_historical  # noqa: E402
from kdd.ingest.rst_parser import extract_rst_references, mask_rst_blocks  # noqa: E402

SCHEMA_VERSION = "1.0"
DOC_SUFFIX = {".md", ".markdown", ".rst"}
CODE_SUFFIX = {".py"}
_SEP = "\x01"


def git(root: Path, *args: str, timeout: int = 300) -> str:
    p = subprocess.run(["git", *args], cwd=str(root), capture_output=True,
                       text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"git {args[0]}: {p.stderr.strip()[:200]}")
    return p.stdout


def show(root: Path, rev: str, path: str) -> str | None:
    p = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=str(root),
                       capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


@dataclass
class Instance:
    instance_id: str
    repository: str
    label: str                 # "positive" | "negative"
    commit: str
    commit_date: str
    doc_path: str
    code_path: str
    link_evidence: str         # why the doc is considered to describe the code
    code_files_changed: int
    doc_changed_in_commit: bool

    def as_dict(self) -> dict:
        return asdict(self)


def doc_references(root: Path, rev: str, doc: str) -> set[str]:
    """Code paths and module names a documentation file refers to."""
    text = show(root, rev, doc)
    if not text:
        return set()
    if doc.lower().endswith(".rst"):
        refs, links = extract_rst_references(mask_rst_blocks(mask_code_blocks(text)))
    else:
        refs, links = extract_references(mask_code_blocks(text))
    return set(refs) | set(links)


def build_link_map(root: Path, head: str) -> tuple[dict[str, set[str]], dict[str, str]]:
    """Map each code file to the documentation files that describe it.

    Two link types, mirroring the doc-to-code linking used by the detector:
      path    the document names the file directly
      module  the document names a dotted module that resolves to the file
    """
    tree = git(root, "ls-tree", "-r", "--name-only", head).splitlines()
    code_files = {f for f in tree if Path(f).suffix in CODE_SUFFIX}
    doc_files = [
        f for f in tree
        if Path(f).suffix.lower() in DOC_SUFFIX
        and not is_historical(f)
        and not f.lower().startswith(("test/", "tests/"))
    ]

    # dotted module name -> file, and every suffix of it, since documentation
    # writes "flask.app" for "src/flask/app.py"
    module_of: dict[str, str] = {}
    for f in code_files:
        p = Path(f).with_suffix("")
        parts = [x for x in p.parts if x != "__init__"]
        for i in range(len(parts)):
            dotted = ".".join(parts[i:])
            if dotted:
                module_of.setdefault(dotted, f)

    # top-level class and function name -> file. Documentation refers to code by
    # symbol far more often than by path, so without this the link map is nearly
    # empty and almost no instances are produced.
    symbol_of: dict[str, str] = {}
    ambiguous: set[str] = set()
    for f in code_files:
        src = show(root, head, f)
        if not src:
            continue
        try:
            tree_ast = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree_ast):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if len(node.name) < 4 or node.name.startswith("_"):
                    continue
                if node.name in symbol_of and symbol_of[node.name] != f:
                    ambiguous.add(node.name)   # defined in several files
                symbol_of.setdefault(node.name, f)
    for name in ambiguous:
        symbol_of.pop(name, None)

    code_to_docs: dict[str, set[str]] = defaultdict(set)
    evidence: dict[str, str] = {}

    for doc in doc_files:
        for ref in doc_references(root, head, doc):
            ref = ref.strip().lstrip("./")
            if ref in code_files:
                code_to_docs[ref].add(doc)
                evidence[(doc, ref)] = "path reference"
            elif ref in module_of:
                target = module_of[ref]
                code_to_docs[target].add(doc)
                evidence[(doc, target)] = f"module reference '{ref}'"
            elif "." in ref and ref.rsplit(".", 1)[0] in module_of:
                target = module_of[ref.rsplit(".", 1)[0]]
                code_to_docs[target].add(doc)
                evidence[(doc, target)] = f"dotted reference '{ref}'"
            else:
                leaf = ref.rsplit(".", 1)[-1].rstrip("()")
                if leaf in symbol_of:
                    target = symbol_of[leaf]
                    code_to_docs[target].add(doc)
                    evidence[(doc, target)] = f"symbol '{leaf}' defined there"

    return code_to_docs, evidence


def commit_file_lists(root: Path, limit: int) -> list[tuple[str, str, set[str]]]:
    """(sha, iso date, changed files) for the most recent non-merge commits."""
    raw = git(root, "log", "--no-merges", "--name-only",
              f"-{limit}", f"--pretty=format:C{_SEP}%H{_SEP}%aI")
    out: list[tuple[str, str, set[str]]] = []
    sha = date = ""
    files: set[str] = set()
    for line in raw.split("\n"):
        if line.startswith("C" + _SEP):
            if sha:
                out.append((sha, date, files))
            _, sha, date = line.split(_SEP)
            files = set()
        elif line.strip():
            files.add(line.strip())
    if sha:
        out.append((sha, date, files))
    return out


def mine(root: Path, name: str, max_commits: int) -> list[Instance]:
    head = git(root, "rev-parse", "HEAD").strip()
    code_to_docs, evidence = build_link_map(root, head)
    if not code_to_docs:
        return []

    instances: list[Instance] = []
    seen: set[tuple] = set()

    for sha, date, changed in commit_file_lists(root, max_commits):
        changed_code = [f for f in changed if f in code_to_docs]
        if not changed_code:
            continue

        for code_path in changed_code:
            for doc in code_to_docs[code_path]:
                key = (sha, doc, code_path)
                if key in seen:
                    continue
                seen.add(key)
                doc_changed = doc in changed
                instances.append(Instance(
                    instance_id=f"{name}-{sha[:8]}-{len(instances)}",
                    repository=name,
                    label="positive" if doc_changed else "negative",
                    commit=sha,
                    commit_date=date,
                    doc_path=doc,
                    code_path=code_path,
                    link_evidence=evidence.get((doc, code_path), "reference"),
                    code_files_changed=len([f for f in changed
                                            if Path(f).suffix in CODE_SUFFIX]),
                    doc_changed_in_commit=doc_changed,
                ))
    return instances


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the KDD-CoChange dataset")
    ap.add_argument("--repos", nargs="+", required=True)
    ap.add_argument("--out", default=str(Path(__file__).parent / "cochange"))
    ap.add_argument("--max-commits", type=int, default=1500)
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    all_inst: list[Instance] = []
    per_repo: list[dict] = []

    for repo in args.repos:
        root = Path(repo).resolve()
        if not (root / ".git").exists():
            continue
        name = root.name
        try:
            inst = mine(root, name, args.max_commits)
        except (RuntimeError, subprocess.TimeoutExpired) as exc:
            print(f"skip {name}: {exc}", file=sys.stderr)
            continue
        pos = sum(1 for i in inst if i.label == "positive")
        all_inst.extend(inst)
        per_repo.append({"repository": name, "instances": len(inst),
                         "positive": pos, "negative": len(inst) - pos})
        print(f"{name:16} {len(inst):6} instances  {pos:5} positive",
              file=sys.stderr)

    pos = sum(1 for i in all_inst if i.label == "positive")
    manifest = {
        "name": "KDD-CoChange",
        "schema_version": SCHEMA_VERSION,
        "generated": datetime.now(timezone.utc).isoformat(),
        "protocol": (
            "Adapted from Liu et al., 'Just-In-Time Obsolete Comment Detection "
            "and Update', IEEE TSE 49(1), 2023. Their rule labels a "
            "(code change, comment) pair positive when the comment was changed "
            "in the same commit. This dataset lifts that rule from method "
            "comments to repository documentation: a (code change, documentation "
            "file) pair is positive when the documentation was changed in the "
            "same commit."
        ),
        "known_limitations": {
            "noisy_negatives": (
                "Some negatives are documentation that should have been updated "
                "and was not. Liu et al. report the same limitation and treat it "
                "as minimal, citing Fluri et al. that over 97% of comment changes "
                "occur in the same revision as the code."
            ),
            "class_imbalance": (
                "CUP2 reports roughly 1:38. Their Section 8.2 shows balanced "
                "training, balanced batch sampling and focal loss all failed to "
                "improve F1 over the raw distribution."
            ),
            "link_map_at_head": (
                "Documentation-to-code references are extracted once at HEAD and "
                "applied across history, so links created or removed mid-history "
                "are approximated."
            ),
        },
        "repositories": per_repo,
        "totals": {
            "instances": len(all_inst),
            "positive": pos,
            "negative": len(all_inst) - pos,
            "positive_rate": round(pos / len(all_inst), 4) if all_inst else 0.0,
            "repositories": len(per_repo),
        },
    }

    (out / "instances.jsonl").write_text(
        "\n".join(json.dumps(i.as_dict()) for i in all_inst) + "\n",
        encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2),
                                       encoding="utf-8")

    t = manifest["totals"]
    print(f"\nKDD-CoChange: {t['instances']} instances "
          f"({t['positive']} positive, {t['negative']} negative, "
          f"{t['positive_rate']:.1%} positive) from {t['repositories']} repositories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
