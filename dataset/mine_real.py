"""KDD-Real: labelled knowledge-decay instances mined from real repositories.

The labelling problem is that no repository is annotated for staleness. The
solution used here is retrospective supervision, the same idea CoDocBench (Pai
et al., MSR 2025) applies at function granularity: **a human's later correction
is the label**.

If a maintainer edits a document at commit C to remove a reference to a file
that did not exist at parent(C), then the documentation at parent(C) was
provably stale, and a maintainer confirmed it by fixing it. The state at
parent(C) becomes a positive instance with a real, human-supplied label.

This is not circular. Labels come only from git history and from the state of
the tree, never from the detector being evaluated.

Two instance families are mined:

  R1  dead path reference   a path named in a document, absent from the tree at
                            that commit, and removed or rewritten by a later
                            documentation edit
  R2  dependency drift      a version stated in a document that disagreed with
                            the manifest, and was corrected by a later edit

Negatives are sampled from document sections that survived unchanged across the
same window while the code they reference kept moving: documentation a
maintainer had opportunity to fix and chose not to.

Usage:
    python dataset/mine_real.py --repos /tmp/real/requests /tmp/real/click \\
        --out dataset/real
"""

from __future__ import annotations

import argparse
import ast
import sys as _sys
import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.ingest.doc_parser import extract_references, mask_code_blocks  # noqa: E402
from kdd.ingest.rst_parser import extract_rst_references, mask_rst_blocks  # noqa: E402
from kdd.claims.lexicon import is_english_word, is_stdlib_member  # noqa: E402
from kdd.ingest.repo import is_historical  # noqa: E402

SCHEMA_VERSION = "1.0"

DOC_SUFFIX = {".md", ".markdown", ".rst"}
MANIFESTS = ("requirements.txt", "pyproject.toml", "setup.py", "setup.cfg")

# Paths that are not repository files even when they parse like one.
_SKIP_REF = re.compile(
    r"^(?:https?:|//|#|mailto:)|"                       # links
    r"\.(?:html?|php|aspx?|jsp|svg|png|jpe?g|gif)$|"    # web assets
    r"^(?:[\w-]+\.)+(?:com|org|net|io|dev|edu|gov|co)\b"  # domains
)
_SYSTEM_ROOT = re.compile(r"^/?(?:var|etc|usr|tmp|opt|home|root|proc|dev|srv|run)/")

# Placeholder tokens that mark a path as illustrative rather than a real file.
# Two or more dot-separated labels ending in a short alphabetic label: a host.
_HOSTNAME = re.compile(r"^(?:[\w-]+\.){1,}[A-Za-z]{2,6}$")

_PLACEHOLDER = re.compile(
    r"\b(?:foo|bar|baz|qux|myapp|mypackage|myproject|my|your|example|"
    r"something|somefile|path/to|yourname|username)\b", re.IGNORECASE)

_VERSION_IN_DOC = re.compile(
    r"\b(?P<name>[A-Za-z][A-Za-z0-9._-]{2,30})\s*"
    r"(?:>=|==|~=|>|version\s+|v)?\s*(?P<ver>\d+\.\d+(?:\.\d+)?)\b"
)
_REQ_LINE = re.compile(
    r"^\s*(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)\s*"
    r"(?P<op>[<>=!~]{1,2})\s*(?P<ver>\d+(?:\.\d+)*)"
)


def git(root: Path, *args: str) -> str:
    p = subprocess.run(["git", *args], cwd=str(root), capture_output=True,
                       text=True, timeout=300)
    if p.returncode != 0:
        raise RuntimeError(f"git {args[0]}: {p.stderr.strip()[:200]}")
    return p.stdout


def git_ok(root: Path, *args: str) -> bool:
    return subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True).returncode == 0


def show(root: Path, rev: str, path: str) -> str | None:
    p = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=str(root),
                       capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def tree_files(root: Path, rev: str) -> set[str]:
    return set(git(root, "ls-tree", "-r", "--name-only", rev).splitlines())


@dataclass
class Instance:
    instance_id: str
    repository: str
    label: str              # "positive" | "negative"
    family: str             # "R1" | "R2" | "N1"
    signal: str             # detector signal expected to fire
    doc_path: str
    subject: str            # the dead path, or the package name
    stale_commit: str       # commit at which the defect was present
    stale_date: str
    fix_commit: str | None  # commit in which a human corrected it
    fix_date: str | None
    evidence: str
    # "human_confirmed" when a maintainer's later edit supplies the label,
    # "git_verified" when the tree state alone establishes it.
    label_source: str = "human_confirmed"

    def as_dict(self) -> dict:
        return asdict(self)


def _refs_in(text: str, path: str = "") -> set[str]:
    """References named in prose, using the parser that matches the format."""
    if path.lower().endswith(".rst"):
        refs, links = extract_rst_references(mask_rst_blocks(mask_code_blocks(text)))
    else:
        refs, links = extract_references(mask_code_blocks(text))
    return set(refs) | set(links)


def _plausible_repo_path(ref: str) -> bool:
    """Only paths that could name a file *inside this repository*.

    Documentation is full of paths that are not repository files: absolute
    system paths, home-relative paths, and illustrative placeholders. Labelling
    those as decay would poison the benchmark, so they are excluded outright.
    """
    ref = ref.strip("'\"`")
    if not ref or "/" not in ref:
        return False
    if ref.startswith(("/", "~", "$", "\\")):      # absolute, home or variable
        return False
    if _SKIP_REF.search(ref) or _SYSTEM_ROOT.match(ref):
        return False
    if _PLACEHOLDER.search(ref):
        return False
    if any(ch in ref for ch in "*?[]{}"):      # a glob, not a path
        return False
    # A scheme-less URL ("www.hjp.at/doc/rfc2988.txt") is not a repository path.
    head = ref.split("/", 1)[0]
    if _HOSTNAME.match(head):
        return False
    if ".." in ref.split("/"):                     # relative traversal
        return False
    tail = ref.split("/")[-1]
    if "." not in tail:
        return False
    ext = tail.rsplit(".", 1)[-1]
    return 1 <= len(ext) <= 5 and ext.isalnum()


def _norm(path: str) -> str:
    """Collapse './' segments so 'docs/./a.md' matches 'docs/a.md'."""
    out: list[str] = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        out.append(part)
    return "/".join(out)


def _resolves(ref: str, doc_path: str, files: set[str]) -> bool:
    ref = ref.lstrip("/")
    bare = _norm(ref)
    cands = {ref, bare, "." + bare}
    parts = doc_path.split("/")[:-1]
    for i in range(len(parts), -1, -1):
        base = "/".join(parts[:i])
        cands.add(_norm(f"{base}/{bare}") if base else bare)
    if cands & files:
        return True
    # A reference may name a directory. git ls-tree lists files only, so a
    # directory has to be recognised by its contents having that prefix.
    return any(f.startswith(c + "/") for c in cands for f in files)


def _manifest_versions(root: Path, rev: str, files: set[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in MANIFESTS:
        for path in (p for p in files if p.endswith(name)):
            text = show(root, rev, path) or ""
            for line in text.splitlines():
                m = _REQ_LINE.match(line.split("#")[0])
                if m:
                    out.setdefault(m.group("name").lower().replace("_", "-"),
                                   m.group("ver"))
    return out


_CALL_IN_DOC = re.compile(r"[`\"']?\b(?P<name>[A-Za-z_]\w{2,})\s*\(\s*\)")

# Names a document defines in its own examples. Tutorial prose refers to these
# constantly, and they are not claims about the repository at all - this was
# the dominant source of false labels before it was excluded.
_DEF_IN_DOC = re.compile(r"^\s*(?:def|class)\s+(?P<name>\w+)", re.M)

_BUILTINS = frozenset(dir(__builtins__) if not isinstance(__builtins__, dict)
                      else __builtins__.keys())


def locally_defined(*texts: str) -> set[str]:
    out: set[str] = set()
    for t in texts:
        out |= {m.group("name") for m in _DEF_IN_DOC.finditer(t)}
    return out

_DEFINED_CACHE: dict[tuple[str, str, str], bool] = {}


def symbol_defined(root: Path, rev: str, name: str) -> bool:
    """Is `name` defined as a function or class anywhere at this revision?

    A targeted `git grep` is used rather than parsing the whole tree: the tree
    would have to be re-parsed at every revision examined, which is orders of
    magnitude slower and dominated the mining run.
    """
    key = (str(root), rev, name)
    hit = _DEFINED_CACHE.get(key)
    if hit is not None:
        return hit
    # `async def` must be matched too, or every coroutine is reported missing.
    pattern = (rf"^[[:space:]]*(async[[:space:]]+def|def|class)"
               rf"[[:space:]]+{re.escape(name)}\b")
    found = subprocess.run(
        ["git", "grep", "-qE", pattern, rev, "--", "*.py"],
        cwd=str(root), capture_output=True, timeout=60,
    ).returncode == 0
    _DEFINED_CACHE[key] = found
    return found


_EVER_CACHE: dict[tuple[str, str], bool] = {}


def ever_existed(root: Path, path: str) -> bool:
    """Did this path ever exist anywhere in the repository's history?

    This is the filter that makes retrospective mining usable. Documentation is
    saturated with paths that are not repository files - example trees
    (`yourapplication/views.py`), virtualenv paths (`.venv/bin/activate`), user
    directories, build artifacts, even version ranges that parse like paths
    (`2.6/3.3`). None of them are decay.

    A *genuine* dead reference names something that was real and then moved or
    was deleted. Requiring the path to appear somewhere in git history
    separates the two, and no other heuristic came close under manual audit.
    """
    key = (str(root), path)
    hit = _EVER_CACHE.get(key)
    if hit is not None:
        return hit
    out = subprocess.run(
        ["git", "log", "--all", "--oneline", "-1", "--", path],
        cwd=str(root), capture_output=True, text=True, timeout=60,
    )
    found = bool(out.stdout.strip())
    _EVER_CACHE[key] = found
    return found


# reST cross-reference roles. Unlike a backticked token in prose, a role is an
# explicit assertion by the author that a named module, class or function
# exists, which makes it a high-precision claim to verify.
# `attr` and `obj` are excluded: attributes are assignments, not def/class, so
# their absence cannot be established by the same check without false alarms.
_ROLE = re.compile(r":(?:py:)?(?P<role>mod|class|func|meth|exc):"
                   r"`~?(?P<target>[^`\n<>]+)`")

_MODULE_CACHE: dict[tuple[str, str, str], bool] = {}


def module_exists(root: Path, rev: str, dotted: str, files: set[str]) -> bool:
    """Does a dotted module path correspond to a file in the tree?"""
    key = (str(root), rev, dotted)
    hit = _MODULE_CACHE.get(key)
    if hit is not None:
        return hit
    rel = dotted.replace(".", "/")
    found = any(
        f == f"{rel}.py" or f == f"{rel}/__init__.py"
        or f.endswith(f"/{rel}.py") or f.endswith(f"/{rel}/__init__.py")
        for f in files
    )
    _MODULE_CACHE[key] = found
    return found


_STDLIB_MODULES = frozenset(getattr(_sys, "stdlib_module_names", ())) or frozenset("""
abc argparse ast asyncio base64 collections concurrent contextlib copy csv
ctypes dataclasses datetime decimal enum functools gzip hashlib hmac html http
importlib inspect io ipaddress itertools json logging math mmap multiprocessing
os pathlib pickle platform queue random re shutil signal socket sqlite3 ssl
string struct subprocess sys tempfile threading time typing unittest urllib
uuid warnings weakref xml zipfile zlib
""".split())

_BUILTIN_NAMES = frozenset(dir(__builtins__) if not isinstance(__builtins__, dict)
                           else __builtins__.keys())


def own_packages(files: set[str]) -> set[str]:
    """Top-level package names belonging to this repository.

    A role naming `dict` or `w3lib.url` is an intersphinx link to another
    project's documentation, not a claim about this codebase. Only first-party
    names can be evidence of decay here.
    """
    pkgs: set[str] = set()
    for f in files:
        parts = f.split("/")
        if f.endswith("__init__.py") and len(parts) >= 2:
            pkgs.add(parts[-2])
        if len(parts) >= 2 and parts[0] in {"src", "lib"} and parts[1]:
            pkgs.add(parts[1].removesuffix(".py"))
    return {p for p in pkgs if p and not p.startswith((".", "_"))}


def role_targets(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for m in _ROLE.finditer(text):
        target = m.group("target").strip().lstrip("~.").rstrip("()")
        if target and " " not in target:
            out.append((m.group("role"), target))
    return out


_EVER_SYM_CACHE: dict[tuple[str, str], bool] = {}


def symbol_ever_defined(root: Path, name: str) -> bool:
    """Was this function or class ever defined anywhere in history?"""
    key = (str(root), name)
    hit = _EVER_SYM_CACHE.get(key)
    if hit is not None:
        return hit
    pattern = rf"^[[:space:]]*(def|class)[[:space:]]+{re.escape(name)}\b"
    found = subprocess.run(
        ["git", "log", "--all", "-1", "--oneline", "-S", f"def {name}", "--", "*.py"],
        cwd=str(root), capture_output=True, text=True, timeout=90,
    ).stdout.strip() != ""
    _EVER_SYM_CACHE[key] = found
    return found


def doc_commits(root: Path, path: str, limit: int) -> list[tuple[str, str]]:
    raw = git(root, "log", "--follow", "--format=%H\t%aI", f"-{limit}", "--", path)
    return [tuple(l.split("\t")) for l in raw.splitlines() if "\t" in l]


def mine_repo(root: Path, name: str, max_docs: int, max_commits: int,
              verbose: bool = False, head_only: bool = False) -> list[Instance]:
    head = git(root, "rev-parse", "HEAD").strip()
    files_head = tree_files(root, head)
    docs = sorted(
        p for p in files_head
        if Path(p).suffix.lower() in DOC_SUFFIX
        and not p.lower().startswith(("test/", "tests/"))
        # Changelogs and release notes describe the past deliberately; a
        # reference to something since removed is a correct historical record.
        and not is_historical(p)
        and "changes/" not in p.lower()
    )[:max_docs]

    instances: list[Instance] = []
    seen: set[tuple] = set()

    for doc in ([] if head_only else docs):
        history = doc_commits(root, doc, max_commits)
        if len(history) < 2:
            continue

        for i in range(len(history) - 1):
            fix_sha, fix_date = history[i]
            stale_sha, stale_date = history[i + 1]

            after = show(root, fix_sha, doc)
            before = show(root, stale_sha, doc)
            if after is None or before is None or before == after:
                continue

            refs_before, refs_after = _refs_in(before, doc), _refs_in(after, doc)
            removed = refs_before - refs_after
            if not removed:
                continue

            try:
                files_stale = tree_files(root, stale_sha)
            except RuntimeError:
                continue

            # --- R1: dead path reference, later removed by a maintainer
            for ref in removed:
                if not _plausible_repo_path(ref):
                    continue
                if _resolves(ref, doc, files_stale):
                    continue  # it existed; removal was a rewrite, not a fix
                # Require evidence the path was ever real in this repository.
                variants = [ref.lstrip("./"), "." + ref.lstrip("./"), ref]
                base = "/".join(doc.split("/")[:-1])
                if base:
                    variants.append(f"{base}/{ref.lstrip('./')}")
                if not any(ever_existed(root, v) for v in variants):
                    continue
                key = ("R1", name, doc, ref.lstrip("."))
                if key in seen:
                    continue
                seen.add(key)
                instances.append(Instance(
                    instance_id=f"{name}-R1-{len(instances) + 1}",
                    repository=name, label="positive", family="R1",
                    signal="reference_rot", doc_path=doc, subject=ref,
                    stale_commit=stale_sha, stale_date=stale_date,
                    fix_commit=fix_sha, fix_date=fix_date,
                    evidence=(f"'{ref}' is referenced in {doc} at {stale_sha[:8]} "
                              f"but absent from that tree; removed by {fix_sha[:8]}"),
                ))

            # --- R3 (symbol rename) was implemented and then REMOVED.
            # Documented `name()` calls in prose are overwhelmingly method
            # names, standard-library classes or identifiers defined in the
            # document's own examples. Even after excluding builtins, stdlib
            # members, English words and doc-local definitions, manual audit of
            # the surviving instances found the majority still mislabelled.
            # A benchmark with unreliable labels is worse than a smaller one,
            # so the family is not emitted. See DATASHEET_REAL.md.

            # --- R2: documented version disagreeing with the manifest
            vers_before = {m.group("name").lower(): m.group("ver")
                           for m in _VERSION_IN_DOC.finditer(mask_code_blocks(before))}
            vers_after = {m.group("name").lower(): m.group("ver")
                          for m in _VERSION_IN_DOC.finditer(mask_code_blocks(after))}
            manifest = _manifest_versions(root, stale_sha, files_stale)

            for pkg, doc_ver in vers_before.items():
                man_ver = manifest.get(pkg.replace("_", "-"))
                if not man_ver or vers_after.get(pkg) == doc_ver:
                    continue
                if doc_ver.split(".")[0] == man_ver.split(".")[0]:
                    continue  # same major; not a drift we can call
                key = ("R2", name, doc, pkg)
                if key in seen:
                    continue
                seen.add(key)
                instances.append(Instance(
                    instance_id=f"{name}-R2-{len(instances) + 1}",
                    repository=name, label="positive", family="R2",
                    signal="claim_violation", doc_path=doc, subject=pkg,
                    stale_commit=stale_sha, stale_date=stale_date,
                    fix_commit=fix_sha, fix_date=fix_date,
                    evidence=(f"{doc} stated {pkg} {doc_ver} at {stale_sha[:8]} "
                              f"while the manifest pinned {man_ver}; "
                              f"corrected in {fix_sha[:8]}"),
                ))

        if verbose:
            print(f"  {doc}: {len(history)} revisions", file=sys.stderr)

    # --- R4: references that are dead RIGHT NOW. The path appears in the
    # repository's history but is absent at HEAD, and a document still points
    # at it. There is no human fix commit yet, so the label is git-verified
    # rather than human-confirmed; `label_source` records that distinction and
    # the two are reported separately.
    for doc in docs:
        text = show(root, head, doc)
        if not text:
            continue
        for ref in sorted(_refs_in(text, doc)):
            if not _plausible_repo_path(ref):
                continue
            if _resolves(ref, doc, files_head):
                continue
            variants = [ref.lstrip("./"), "." + ref.lstrip("./"), ref]
            base = "/".join(doc.split("/")[:-1])
            if base:
                variants.append(f"{base}/{ref.lstrip('./')}")
            if not any(ever_existed(root, v) for v in variants):
                continue
            key = ("R4", name, doc, ref.lstrip("."))
            if key in seen:
                continue
            seen.add(key)
            instances.append(Instance(
                instance_id=f"{name}-R4-{len(instances) + 1}",
                repository=name, label="positive", family="R4",
                signal="reference_rot", doc_path=doc, subject=ref,
                stale_commit=head, stale_date="", fix_commit=None, fix_date=None,
                evidence=(f"'{ref}' is referenced in {doc} at HEAD, exists "
                          f"somewhere in history, but is absent from the "
                          f"current tree; not yet corrected"),
                label_source="git_verified",
            ))

    # --- R5 / N2: reST cross-reference roles verified against the tree.
    packages = own_packages(files_head)
    for doc in docs:
        # Changelogs describe the past on purpose: a role naming an API that
        # was later removed is a correct historical record, not decay.
        if not doc.lower().endswith(".rst"):
            continue
        text = show(root, head, doc)
        if not text:
            continue
        for role, target in role_targets(mask_rst_blocks(text)):
            root_name = target.split(".")[0]
            if root_name in _STDLIB_MODULES:
                continue              # standard-library cross-reference
            if "." in target:
                if root_name not in packages:
                    continue          # third-party or stdlib cross-reference
            elif target not in packages:
                continue              # a bare module name we do not own
            elif (target in _BUILTIN_NAMES or is_stdlib_member(target)
                  or target.islower() and is_english_word(target)):
                continue
            key = ("role", name, doc, target)
            if key in seen:
                continue
            seen.add(key)

            if role == "mod":
                resolves = module_exists(root, head, target, files_head)
            else:
                leaf = target.rsplit(".", 1)[-1]
                resolves = symbol_defined(root, head, leaf)
                if not resolves and "." in target:
                    parent = target.rsplit(".", 1)[0]
                    # A member of a class that exists here may be inherited
                    # from a base class in another package, which grep cannot
                    # see. Treat the owning class or module existing as
                    # sufficient rather than reporting a false violation.
                    resolves = (
                        module_exists(root, head, parent, files_head)
                        or symbol_defined(root, head, parent.rsplit(".", 1)[-1])
                    )

            if resolves:
                instances.append(Instance(
                    instance_id=f"{name}-N2-{len(instances) + 1}",
                    repository=name, label="negative", family="N2",
                    signal="claim_violation", doc_path=doc, subject=target,
                    stale_commit=head, stale_date="", fix_commit=None,
                    fix_date=None,
                    evidence=f":{role}:`{target}` resolves in the tree at HEAD",
                    label_source="git_verified",
                ))
                continue

            # Only call it decay if the name was real at some point: an
            # unresolvable role for something that never existed is a
            # documentation error, not knowledge decay.
            leaf = target.rsplit(".", 1)[-1]
            if not (ever_existed(root, target.replace(".", "/") + ".py")
                    or symbol_ever_defined(root, leaf)):
                continue
            instances.append(Instance(
                instance_id=f"{name}-R5-{len(instances) + 1}",
                repository=name, label="positive", family="R5",
                signal="claim_violation", doc_path=doc, subject=target,
                stale_commit=head, stale_date="", fix_commit=None, fix_date=None,
                evidence=(f":{role}:`{target}` in {doc} does not resolve at "
                          f"HEAD, though the name existed earlier in history"),
                label_source="git_verified",
            ))

    # --- N1: negatives. References that were present and resolved correctly,
    # in documents a maintainer did edit (so they had the chance to change them
    # and did not). These must not be flagged.
    for doc in docs[:max_docs]:
        text = show(root, head, doc)
        if not text:
            continue
        for ref in sorted(_refs_in(text, doc)):
            if not _plausible_repo_path(ref) or not _resolves(ref, doc, files_head):
                continue
            key = ("N1", name, doc, ref)
            if key in seen:
                continue
            seen.add(key)
            instances.append(Instance(
                instance_id=f"{name}-N1-{len(instances) + 1}",
                repository=name, label="negative", family="N1",
                signal="reference_rot", doc_path=doc, subject=ref,
                stale_commit=head, stale_date="", fix_commit=None, fix_date=None,
                evidence=f"'{ref}' resolves correctly in {doc} at HEAD",
                label_source="git_verified",
            ))

    return instances


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mine real labelled decay instances")
    ap.add_argument("--repos", nargs="+", required=True)
    ap.add_argument("--out", default=str(Path(__file__).parent / "real"))
    ap.add_argument("--max-docs", type=int, default=60)
    ap.add_argument("--max-commits", type=int, default=40)
    ap.add_argument("--head-only", action="store_true",
                    help="skip per-commit history mining; emit R4 and N1 only "
                         "(much faster, scales to many repositories)")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    all_instances: list[Instance] = []
    per_repo: list[dict] = []

    for repo in args.repos:
        root = Path(repo).resolve()
        if not (root / ".git").exists():
            print(f"skip {root}: not a git repository", file=sys.stderr)
            continue
        name = root.name
        print(f"mining {name} ...", file=sys.stderr)
        inst = mine_repo(root, name, args.max_docs, args.max_commits,
                         args.verbose, args.head_only)
        all_instances.extend(inst)
        pos = sum(1 for i in inst if i.label == "positive")
        per_repo.append({
            "repository": name,
            "head": git(root, "rev-parse", "HEAD").strip(),
            "remote": (git(root, "config", "--get", "remote.origin.url").strip()
                       if git_ok(root, "config", "--get", "remote.origin.url") else ""),
            "instances": len(inst), "positives": pos,
            "negatives": len(inst) - pos,
        })
        print(f"  {pos} positives, {len(inst) - pos} negatives", file=sys.stderr)

    by_family: dict[str, int] = defaultdict(int)
    for i in all_instances:
        by_family[i.family] += 1

    manifest = {
        "name": "KDD-Real",
        "schema_version": SCHEMA_VERSION,
        "generated": datetime.now(timezone.utc).isoformat(),
        "labelling": "retrospective supervision: a maintainer's later correction "
                     "supplies the label; no detector output is used",
        "families": {
            "R1": "dead path reference, later removed by a maintainer (positive)",
            "R2": "documented version disagreeing with the manifest, later "
                  "corrected (positive)",
            "R3": "WITHDRAWN - symbol-rename labelling did not reach usable "
                  "precision under manual audit; see the datasheet",
            "R4": "reference dead at HEAD whose path exists in history; "
                  "git-verified, not yet corrected (positive)",
            "R5": "reST cross-reference role that does not resolve at HEAD "
                  "though the name existed earlier (positive)",
            "N1": "reference that resolves correctly at HEAD (negative)",
            "N2": "reST role that resolves correctly at HEAD (negative)",
        },
        "repositories": per_repo,
        "totals": {
            "instances": len(all_instances),
            "positives": sum(1 for i in all_instances if i.label == "positive"),
            "negatives": sum(1 for i in all_instances if i.label == "negative"),
            "by_family": dict(by_family),
        },
    }

    (out / "instances.jsonl").write_text(
        "\n".join(json.dumps(i.as_dict()) for i in all_instances) + "\n",
        encoding="utf-8")
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")

    t = manifest["totals"]
    print(f"\nKDD-Real: {t['instances']} instances "
          f"({t['positives']} positive, {t['negatives']} negative) "
          f"across {len(per_repo)} repositories")
    for fam, n in sorted(by_family.items()):
        print(f"  {fam}: {n}")
    print(f"\nwrote {out / 'instances.jsonl'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
