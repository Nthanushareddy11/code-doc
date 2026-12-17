"""Repository access: git history, file discovery, contributor extraction.

Uses `git` via subprocess rather than a binding, so the only requirement is a
git binary on PATH. All history is read in a single `git log` pass.
"""

from __future__ import annotations

import fnmatch
import subprocess
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..models import Contributor

# Directories never worth walking.
SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
    ".tox", ".mypy_cache", ".pytest_cache", "site-packages", ".idea", ".eggs",
}

CODE_GLOBS = ["*.py"]
DOC_GLOBS = ["*.md", "*.markdown", "*.rst"]

# Append-only historical records. A changelog entry is *supposed* to describe
# the past, so measuring it for currency or drift produces only noise. These
# are excluded from the documentation corpus rather than down-weighted.
HISTORICAL_DOCS = {
    "changelog", "changes", "history", "news", "release-notes", "releasenotes",
    "authors", "contributors", "license", "licence", "copying", "notice",
    "code_of_conduct", "security", "migration", "upgrading", "upgrade",
}


# Any token in the stem is enough: "2010-news.md" and "CHANGELOG-v2.md" are
# both historical records, as is anything under a docs/news/ directory.
_HISTORICAL_TOKENS = {
    "changelog", "changes", "changelogs", "history", "news", "releases",
    "release-notes", "releasenotes", "whatsnew",
}


def is_historical(rel: str) -> bool:
    p = Path(rel)
    stem = p.stem.lower().replace("_", "-")
    if stem in HISTORICAL_DOCS or stem.startswith("changelog"):
        return True
    if _HISTORICAL_TOKENS & set(stem.split("-")):
        return True
    return bool(_HISTORICAL_TOKENS & {d.lower() for d in p.parts[:-1]})
CONFIG_NAMES = {
    "requirements.txt", "requirements-dev.txt", "pyproject.toml", "setup.py",
    "setup.cfg", "Pipfile", "environment.yml", "docker-compose.yml",
    "docker-compose.yaml", "Dockerfile", ".env.example", "Makefile",
}

# NOTE: \x1e and \x1d are line boundaries for str.splitlines(), which
# silently shreds the commit header. \x01 is not, so it is safe as a separator.
_SEP = "\x01"


@dataclass
class FileHistory:
    """Per-file commit metadata derived from git log."""

    path: str
    commits: int = 0
    last_modified: datetime | None = None
    first_modified: datetime | None = None
    authors: set[str] = field(default_factory=set)
    # commits on THIS file per author, and each author's last touch of it.
    # Whole-repo commit counts are a poor ownership proxy: one commit from a
    # prolific contributor would otherwise outweigh a file's real maintainer.
    author_commits: dict[str, int] = field(default_factory=dict)
    author_last: dict[str, datetime] = field(default_factory=dict)


@dataclass
class RepoSnapshot:
    """Everything read from disk and from git for one repository."""

    root: Path
    code_files: list[str]
    doc_files: list[str]
    config_files: list[str]
    history: dict[str, FileHistory]
    contributors: dict[str, Contributor]
    head: str
    inactivity_days: int = 180

    def file_history(self, path: str) -> FileHistory:
        return self.history.get(path, FileHistory(path=path))

    def read(self, path: str) -> str:
        try:
            return (self.root / path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def exists(self, path: str) -> bool:
        candidate = (self.root / path).resolve()
        try:
            candidate.relative_to(self.root.resolve())
        except ValueError:
            return False
        return candidate.exists()


def _run(args: list[str], cwd: Path) -> str:
    proc = subprocess.run(
        args, cwd=str(cwd), capture_output=True, text=True, timeout=300
    )
    if proc.returncode != 0:
        raise RuntimeError(f"{' '.join(args[:3])} failed: {proc.stderr.strip()[:300]}")
    return proc.stdout


def _is_git_repo(root: Path) -> bool:
    return (root / ".git").exists()


def _walk(root: Path) -> list[str]:
    """Relative paths of every non-skipped file in the tree."""
    out: list[str] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        out.append(p.relative_to(root).as_posix())
    return sorted(out)


def _classify(paths: list[str]) -> tuple[list[str], list[str], list[str]]:
    code, docs, configs = [], [], []
    for rel in paths:
        name = Path(rel).name
        if name in CONFIG_NAMES:
            configs.append(rel)
        elif any(fnmatch.fnmatch(name, g) for g in CODE_GLOBS):
            code.append(rel)
        elif any(fnmatch.fnmatch(name, g) for g in DOC_GLOBS):
            if not is_historical(rel):
                docs.append(rel)
    return code, docs, configs


def _parse_history(
    root: Path, inactivity_days: int
) -> tuple[dict[str, FileHistory], dict[str, Contributor], str]:
    """Single-pass parse of the full commit log with name-status output."""
    fmt = _SEP.join(["%H", "%aI", "%aE", "%aN"])
    raw = _run(
        ["git", "log", "--no-merges", "--name-only", f"--pretty=format:C{_SEP}{fmt}"],
        root,
    )
    history: dict[str, FileHistory] = {}
    contributors: dict[str, Contributor] = {}
    seen_files: dict[str, set[str]] = defaultdict(set)

    cur_date: datetime | None = None
    cur_email = cur_name = ""

    for line in raw.split("\n"):
        if line.startswith("C" + _SEP):
            _, _sha, date_s, email, name = line.split(_SEP)
            cur_email = email.lower().strip()
            cur_name = name.strip()
            try:
                cur_date = datetime.fromisoformat(date_s)
            except ValueError:
                cur_date = None
            c = contributors.get(cur_email)
            if c is None:
                c = Contributor(id=cur_email, name=cur_name)
                contributors[cur_email] = c
            c.commits += 1
            if cur_date:
                if c.last_seen is None or cur_date > c.last_seen:
                    c.last_seen = cur_date
                if c.first_seen is None or cur_date < c.first_seen:
                    c.first_seen = cur_date
            continue

        path = line.strip().strip("\r")
        if not path:
            continue
        if any(part in SKIP_DIRS for part in Path(path).parts):
            continue

        fh = history.get(path)
        if fh is None:
            fh = FileHistory(path=path)
            history[path] = fh
        fh.commits += 1
        if cur_date:
            # git log is newest-first, so the first sighting is the latest.
            if fh.last_modified is None or cur_date > fh.last_modified:
                fh.last_modified = cur_date
            if fh.first_modified is None or cur_date < fh.first_modified:
                fh.first_modified = cur_date
        if cur_email:
            fh.authors.add(cur_email)
            fh.author_commits[cur_email] = fh.author_commits.get(cur_email, 0) + 1
            if cur_date:
                prev = fh.author_last.get(cur_email)
                if prev is None or cur_date > prev:
                    fh.author_last[cur_email] = cur_date
            seen_files[cur_email].add(path)

    for email, files in seen_files.items():
        contributors[email].files_touched = files

    cutoff = datetime.now(timezone.utc) - timedelta(days=inactivity_days)
    for c in contributors.values():
        setattr(c, "_active", bool(c.last_seen and c.last_seen >= cutoff))

    head = _run(["git", "rev-parse", "HEAD"], root).strip()
    return history, contributors, head


def load_repo(path: str | Path, inactivity_days: int = 180) -> RepoSnapshot:
    """Read a repository from disk, with git history when available.

    A non-git directory is still usable: file mtimes stand in for commit dates
    and the contributor set is empty, which disables the expertise signal.
    """
    root = Path(path).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"not a directory: {root}")

    paths = _walk(root)
    code, docs, configs = _classify(paths)

    if _is_git_repo(root):
        history, contributors, head = _parse_history(root, inactivity_days)
    else:
        history, contributors, head = {}, {}, "(no git)"
        for rel in paths:
            st = (root / rel).stat()
            ts = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc)
            history[rel] = FileHistory(
                path=rel, commits=1, last_modified=ts, first_modified=ts
            )

    return RepoSnapshot(
        root=root,
        code_files=code,
        doc_files=docs,
        config_files=configs,
        history=history,
        contributors=contributors,
        head=head,
        inactivity_days=inactivity_days,
    )
