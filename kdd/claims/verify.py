"""Ground-truth verification of typed claims.

Each ClaimType is routed to its own checker. A claim is VIOLATED only when the
ground truth is populated for that type and positively contradicts the claim;
when the fact base is empty for a type, the verdict is UNRESOLVED rather than a
false accusation. This asymmetry is what keeps precision usable on repositories
with sparse configuration.
"""

from __future__ import annotations

import re
import sys
from collections import Counter

from ..ingest.code_parser import GroundTruth, _norm_pkg
from ..models import Claim, ClaimResult, ClaimType, Verdict
from .lexicon import is_placeholder, is_stdlib_member

_VERSION = re.compile(r"(?P<op>[<>=~!]{0,2})\s*(?P<num>\d+(?:\.\d+)*)")

# Packages named in prose that are commonly external tooling, not dependencies.
_TOOLING = {
    "git", "make", "docker", "python", "pip", "node", "npm", "bash", "sh",
    "curl", "wget", "linux", "macos", "windows", "ubuntu", "conda", "poetry",
    "tox", "venv", "virtualenv", "setuptools", "wheel", "cli", "api", "http",
}

# Names that resolve outside the repository. A documentation reference to one
# of these is not evidence of drift, so it must never become a violation.
# sys.stdlib_module_names exists from Python 3.10. Without it the external-name
# check would silently weaken and report standard-library references as drift,
# so a fallback list covers the modules that actually appear in documentation.
_STDLIB_FALLBACK = frozenset("""
abc argparse ast asyncio base64 bisect builtins bz2 calendar collections
concurrent configparser contextlib copy csv ctypes dataclasses datetime decimal
difflib dis email enum errno faulthandler filecmp fileinput fnmatch fractions
ftplib functools gc getpass gettext glob gzip hashlib heapq hmac html http
imaplib importlib inspect io ipaddress itertools json logging lzma mailbox math
mimetypes mmap multiprocessing numbers operator os pathlib pickle platform
plistlib poplib pprint profile pty queue quopri random re readline reprlib
resource sched secrets select selectors shelve shlex shutil signal site smtplib
socket socketserver sqlite3 ssl stat statistics string struct subprocess symtable
sys sysconfig tarfile tempfile textwrap threading time timeit tkinter token
tokenize traceback tracemalloc types typing unicodedata unittest urllib uuid
venv warnings wave weakref webbrowser xml xmlrpc zipfile zipimport zlib
""".split())

_STDLIB = set(getattr(sys, "stdlib_module_names", ())) or set(_STDLIB_FALLBACK)
_BUILTINS = set(dir(__builtins__)) if isinstance(__builtins__, dict) is False else set(__builtins__)


def _external(name: str, gt: GroundTruth) -> bool:
    low = name.lower()
    return (
        low in _TOOLING
        or low in _STDLIB
        or name in _BUILTINS
        or gt.has_dependency(low)
    )


def _version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(x) for x in text.split(".") if x.isdigit())


def _major(text: str) -> int | None:
    t = _version_tuple(text)
    return t[0] if t else None


def _check_dependency(claim: Claim, gt: GroundTruth) -> ClaimResult:
    name = _norm_pkg(claim.subject)
    if name in _TOOLING:
        return ClaimResult(claim, Verdict.UNRESOLVED, "external tooling, not a manifest entry")
    if not gt.dependencies:
        return ClaimResult(claim, Verdict.UNRESOLVED, "no dependency manifest found")

    if not gt.has_dependency(name):
        if claim.form not in ("strong", "install"):
            # "uses X" / "works with X" is ordinary prose, not an assertion
            # that X is a declared dependency of this project.
            return ClaimResult(
                claim, Verdict.UNRESOLVED,
                f"'{claim.subject}' is mentioned but not asserted as a requirement",
            )
        if _STDLIB and name.replace("-", "_") in _STDLIB:
            return ClaimResult(claim, Verdict.SUPPORTED, "standard library module")
        return ClaimResult(
            claim, Verdict.VIOLATED,
            f"'{claim.subject}' is documented as a requirement but appears in no "
            f"manifest or import in the current tree",
        )

    spec = gt.dependency_spec(name) or ""
    if not claim.detail or not spec:
        return ClaimResult(claim, Verdict.SUPPORTED, f"manifest entry: {name}{spec}")

    cm = _VERSION.search(claim.detail)
    sm = _VERSION.search(spec)
    if not cm or not sm:
        return ClaimResult(claim, Verdict.SUPPORTED, f"manifest entry: {name}{spec}")

    doc_major, code_major = _major(cm.group("num")), _major(sm.group("num"))
    if doc_major is not None and code_major is not None and doc_major != code_major:
        return ClaimResult(
            claim, Verdict.VIOLATED,
            f"documentation states {claim.subject} {claim.detail}, manifest pins "
            f"{name}{spec} (major version differs)",
        )
    return ClaimResult(claim, Verdict.SUPPORTED, f"manifest entry: {name}{spec}")


def _check_config_key(claim: Claim, gt: GroundTruth) -> ClaimResult:
    if claim.subject in gt.env_keys:
        return ClaimResult(claim, Verdict.SUPPORTED, "key read by code or declared in config")
    if is_placeholder(claim.subject):
        return ClaimResult(
            claim, Verdict.UNRESOLVED,
            "placeholder used to illustrate a naming convention",
        )
    if not gt.has_env_manifest:
        # Keys were harvested only from os.environ lookups, which is an
        # incomplete fact base. Absence of evidence is not evidence here.
        return ClaimResult(
            claim, Verdict.UNRESOLVED,
            "no declared configuration manifest, so absence cannot be verified",
        )
    return ClaimResult(
        claim, Verdict.VIOLATED,
        f"documented configuration key '{claim.subject}' is declared in no "
        f"configuration file and is read nowhere in the code",
    )


def _check_symbol(claim: Claim, gt: GroundTruth) -> ClaimResult:
    """Verify a documented symbol.

    A missing referent is only a violation when the documentation scopes it to
    this repository. Three cases carry that evidence:

      dotted    `pkg.module.name` whose head module exists here but tail does not
      call      `name()` that is not a builtin, stdlib or dependency name
      mention   a bare backticked token - never a violation, since it may be a
                flag, parameter, header or literal rather than a symbol
    """
    subject = claim.subject

    if "." in subject:
        if gt.has_module(subject):
            return ClaimResult(claim, Verdict.SUPPORTED, "module exists")
        head, tail = subject.rsplit(".", 1)
        if gt.has_symbol(tail):
            return ClaimResult(claim, Verdict.SUPPORTED, f"symbol '{tail}' exists")
        if gt.has_module(head):
            return ClaimResult(
                claim, Verdict.VIOLATED,
                f"module '{head}' exists in this repository but defines no '{tail}'",
            )
        root = subject.split(".")[0]
        if _external(root, gt):
            return ClaimResult(claim, Verdict.UNRESOLVED, "resolves outside the repository")
        return ClaimResult(claim, Verdict.UNRESOLVED, "dotted name not scoped to this repository")

    if not gt.symbols:
        return ClaimResult(claim, Verdict.UNRESOLVED, "no symbols parsed")
    if gt.has_symbol(subject):
        return ClaimResult(claim, Verdict.SUPPORTED, f"defined at {gt.symbols[subject][0]}")
    if _external(subject, gt) or is_stdlib_member(subject):
        return ClaimResult(claim, Verdict.UNRESOLVED, "builtin, standard library or dependency")
    if is_placeholder(subject):
        return ClaimResult(claim, Verdict.UNRESOLVED, "placeholder name used as an example")

    if claim.form == "call":
        return ClaimResult(
            claim, Verdict.VIOLATED,
            f"documentation calls '{claim.subject}()' but no such function or "
            f"class is defined in the current tree",
        )
    return ClaimResult(
        claim, Verdict.UNRESOLVED,
        "bare identifier: may be a flag, parameter or literal rather than a symbol",
    )


def _resolve_path(subject: str, doc_path: str, gt: GroundTruth) -> str | None:
    """Resolve a documented path the way a reader would.

    Documentation links are written relative to the referring document, or to
    a documentation root above it, not to the repository root. Resolving only
    against the repository root reports most valid links as broken.
    """
    subject = subject.lstrip("/")
    candidates = [subject, subject.lstrip("./"), "." + subject]

    parts = doc_path.split("/")[:-1]
    for i in range(len(parts), -1, -1):
        base = "/".join(parts[:i])
        rel = f"{base}/{subject}" if base else subject
        candidates.append(rel.lstrip("./") if rel.startswith("./") else rel)

    for cand in candidates:
        norm = cand.replace("/./", "/")
        if norm in gt.files:
            return norm
    return None


def _check_file_path(claim: Claim, gt: GroundTruth, doc_path: str = "") -> ClaimResult:
    subject = claim.subject.lstrip("/")
    resolved = _resolve_path(subject, doc_path, gt)
    if resolved:
        return ClaimResult(claim, Verdict.SUPPORTED, f"resolves to {resolved}")
    if is_placeholder(subject):
        return ClaimResult(claim, Verdict.UNRESOLVED, "placeholder path used as an example")
    subject = subject.lstrip("./")
    # tolerate a documented path that differs only by a leading directory
    tail = subject.split("/")[-1]
    matches = [f for f in gt.files if f.endswith("/" + tail) or f == tail]
    if matches:
        return ClaimResult(
            claim, Verdict.VIOLATED,
            f"referenced path '{claim.subject}' does not exist; the file appears "
            f"to have moved to {matches[0]}",
        )
    return ClaimResult(
        claim, Verdict.VIOLATED,
        f"referenced path '{claim.subject}' does not exist in the current tree",
    )


def _check_command(claim: Claim, gt: GroundTruth) -> ClaimResult:
    if not gt.commands:
        return ClaimResult(claim, Verdict.UNRESOLVED, "no Makefile targets discovered")
    if claim.subject in gt.commands:
        return ClaimResult(claim, Verdict.SUPPORTED, "make target exists")
    return ClaimResult(
        claim, Verdict.VIOLATED,
        f"documented command 'make {claim.subject}' has no matching Makefile target",
    )


_ROUTES = {
    ClaimType.DEPENDENCY: _check_dependency,
    ClaimType.CONFIG_KEY: _check_config_key,
    ClaimType.SYMBOL: _check_symbol,
    ClaimType.FILE_PATH: _check_file_path,
    ClaimType.COMMAND: _check_command,
}


def verify(claim: Claim, gt: GroundTruth, doc_path: str = "") -> ClaimResult:
    checker = _ROUTES.get(claim.claim_type)
    if checker is None:
        return ClaimResult(claim, Verdict.UNRESOLVED, "narrative claim, routed for review")
    if claim.claim_type is ClaimType.FILE_PATH:
        return checker(claim, gt, doc_path)
    return checker(claim, gt)


def verify_all(
    claims: list[Claim], gt: GroundTruth, doc_paths: dict[str, str] | None = None
) -> list[ClaimResult]:
    doc_paths = doc_paths or {}
    return [verify(c, gt, doc_paths.get(c.doc_id, "")) for c in claims]


def verification_summary(results: list[ClaimResult]) -> dict[str, object]:
    verdicts = Counter(r.verdict.value for r in results)
    by_type: dict[str, Counter] = {}
    for r in results:
        by_type.setdefault(r.claim.claim_type.value, Counter())[r.verdict.value] += 1

    resolved = verdicts["supported"] + verdicts["violated"]
    return {
        "claims": len(results),
        "supported": verdicts["supported"],
        "violated": verdicts["violated"],
        "unresolved": verdicts["unresolved"],
        "resolution_rate": round(resolved / len(results), 4) if results else 0.0,
        "violation_rate": round(verdicts["violated"] / resolved, 4) if resolved else 0.0,
        "by_type": {k: dict(v) for k, v in sorted(by_type.items())},
    }
