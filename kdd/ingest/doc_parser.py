"""Documentation ingestion.

Markdown files are split at headings into DocUnits. Fenced code blocks are
retained in the raw text but masked before prose-level regex extraction, so a
symbol appearing only inside an example does not become a prose reference.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..models import DocUnit
from .repo import RepoSnapshot

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_SETEXT = re.compile(r"^(=+|-+)\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")

_INLINE_CODE = re.compile(r"`([^`\n]+)`")
_MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_BARE_URL = re.compile(r"(?<![(<\w])(https?://[^\s)>\]]+)")
_PATHLIKE = re.compile(r"\b([\w./-]+/[\w.-]+\.\w{1,5})\b")
_DOTTED = re.compile(r"\b([a-z_][\w]*(?:\.[a-z_][\w]*)+)\b")
_CALLABLE = re.compile(r"\b([A-Za-z_]\w*)\s*\(\s*\)")


def mask_code_blocks(text: str) -> str:
    """Blank out fenced blocks, keeping line count stable."""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return "\n".join(out)


def _slug(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    return re.sub(r"[\s_-]+", "-", s) or "section"


def _split_sections(text: str) -> list[tuple[str, int, int, int]]:
    """Return (heading, level, start_line, end_line) tuples, 1-indexed."""
    lines = text.splitlines()
    marks: list[tuple[str, int, int]] = []
    in_fence = False

    for i, line in enumerate(lines):
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING.match(line)
        if m:
            marks.append((m.group(2).strip(), len(m.group(1)), i))
            continue
        if i > 0 and _SETEXT.match(line) and lines[i - 1].strip():
            level = 1 if line.strip().startswith("=") else 2
            marks.append((lines[i - 1].strip(), level, i - 1))

    sections: list[tuple[str, int, int, int]] = []
    if not marks:
        return [("(document)", 0, 1, max(len(lines), 1))]
    if marks[0][2] > 0:
        sections.append(("(preamble)", 0, 1, marks[0][2]))
    for idx, (title, level, start) in enumerate(marks):
        end = marks[idx + 1][2] if idx + 1 < len(marks) else len(lines)
        sections.append((title, level, start + 1, max(end, start + 1)))
    return sections


def extract_references(prose: str) -> tuple[list[str], list[str]]:
    """Return (code references, link targets) found in prose.

    Code references are file paths, dotted module names, backticked identifiers
    and `name()` call forms. Link targets include both markdown links and bare
    URLs.
    """
    refs: set[str] = set()

    for m in _PATHLIKE.finditer(prose):
        refs.add(m.group(1))
    for m in _DOTTED.finditer(prose):
        token = m.group(1)
        if not token.endswith((".md", ".py", ".txt", ".json", ".yml", ".yaml")):
            refs.add(token)
    for m in _CALLABLE.finditer(prose):
        refs.add(m.group(1))
    for m in _INLINE_CODE.finditer(prose):
        token = m.group(1).strip()
        if 1 < len(token) <= 80 and " " not in token:
            refs.add(token.rstrip("()"))

    links = [m.group(1) for m in _MD_LINK.finditer(prose)]
    links += [m.group(1) for m in _BARE_URL.finditer(prose)]

    # Leading dots are significant (".github/CONTRIBUTING.md"), so only
    # trailing punctuation is stripped.
    cleaned = {r.strip("`").rstrip(".,;:()[]") for r in refs}
    return sorted(x for x in cleaned if x), sorted(set(links))


def parse_markdown(rel_path: str, text: str) -> list[DocUnit]:
    lines = text.splitlines()
    masked = mask_code_blocks(text).splitlines()
    units: list[DocUnit] = []

    for heading, level, start, end in _split_sections(text):
        body = "\n".join(lines[start - 1:end]).strip()
        if not body:
            continue
        prose = "\n".join(masked[start - 1:end])
        refs, links = extract_references(prose)
        units.append(
            DocUnit(
                id=f"{rel_path}#{_slug(heading)}",
                path=rel_path,
                heading=heading,
                level=level,
                text=body,
                line_start=start,
                line_end=end,
                code_refs=refs,
                links=links,
            )
        )

    # Disambiguate repeated headings within one file.
    seen: dict[str, int] = {}
    for u in units:
        n = seen.get(u.id, 0)
        seen[u.id] = n + 1
        if n:
            u.id = f"{u.id}-{n + 1}"
    return units


def ingest_docs(snap: RepoSnapshot) -> list[DocUnit]:
    from .rst_parser import parse_rst

    units: list[DocUnit] = []
    for rel in snap.doc_files:
        suffix = Path(rel).suffix.lower()
        if suffix in {".md", ".markdown"}:
            parsed = parse_markdown(rel, snap.read(rel))
        elif suffix == ".rst":
            parsed = parse_rst(rel, snap.read(rel))
        else:
            continue
        fh = snap.file_history(rel)
        for u in parsed:
            u.last_modified = fh.last_modified
            u.commit_count = fh.commits
        units.extend(parsed)
    return units
