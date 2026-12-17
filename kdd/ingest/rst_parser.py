"""reStructuredText ingestion.

Most Python projects keep their real user documentation in reST under `docs/`,
not in Markdown, so a Markdown-only corpus misses the documentation that
matters most. Section structure in reST is expressed by underlining rather than
by a marker character, and the heading hierarchy is defined by the *order* in
which underline characters first appear in the file.
"""

from __future__ import annotations

import re

from ..models import DocUnit
from .doc_parser import _slug, extract_references

_UNDERLINE = re.compile(r"^([=\-~^\"'`#*+:._])\1{2,}\s*$")
_DIRECTIVE = re.compile(r"^\s*\.\.\s+[\w-]+::")
_LITERAL_LEAD = re.compile(r"::\s*$")

# reST inline roles carry the strongest reference signal available in prose:
# :func:`login`, :mod:`requests.api`, :class:`Session`
_ROLE = re.compile(r":(?P<role>[a-z:]+):`(?P<target>[^`\n]+)`")
_DOUBLE_TICK = re.compile(r"``([^`\n]+)``")
_RST_LINK = re.compile(r"`[^`<]*<(?P<url>[^>]+)>`_")
_RST_TARGET = re.compile(r"^\s*\.\.\s+_[^:]+:\s*(?P<url>\S+)\s*$", re.M)

_CODE_ROLES = {"func", "meth", "class", "mod", "attr", "data", "exc", "obj", "py:func",
               "py:meth", "py:class", "py:mod", "py:attr", "py:data", "py:exc"}


def mask_rst_blocks(text: str) -> str:
    """Blank literal blocks and directive bodies, preserving line count."""
    lines = text.splitlines()
    out: list[str] = []
    skip_indent: int | None = None

    for i, line in enumerate(lines):
        stripped = line.strip()

        if skip_indent is not None:
            indent = len(line) - len(line.lstrip())
            if not stripped:
                out.append("")
                continue
            if indent > skip_indent:
                out.append("")
                continue
            skip_indent = None

        if _DIRECTIVE.match(line):
            skip_indent = len(line) - len(line.lstrip())
            out.append("")
            continue
        if _LITERAL_LEAD.search(line):
            out.append(line[: line.rindex("::")])
            skip_indent = len(line) - len(line.lstrip())
            continue
        out.append(line)

    return "\n".join(out)


def _sections(text: str) -> list[tuple[str, int, int, int]]:
    """Return (title, level, start_line, end_line), 1-indexed.

    Level is assigned by first appearance of each underline character, which is
    how reST itself determines hierarchy.
    """
    lines = text.splitlines()
    order: list[str] = []
    marks: list[tuple[str, int, int]] = []

    i = 0
    while i < len(lines):
        line = lines[i]
        if _UNDERLINE.match(line) and i > 0:
            title = lines[i - 1].strip()
            # a valid underline is at least as long as the title it underlines
            if title and not _UNDERLINE.match(lines[i - 1]) and len(line.strip()) >= len(title) - 1:
                char = line.strip()[0]
                if char not in order:
                    order.append(char)
                # heading starts at the title line, or at an overline above it
                start = i - 1
                if start > 0 and _UNDERLINE.match(lines[start - 1]):
                    start -= 1
                marks.append((title, order.index(char) + 1, start))
                i += 1
                continue
        i += 1

    if not marks:
        return [("(document)", 0, 1, max(len(lines), 1))]

    sections: list[tuple[str, int, int, int]] = []
    if marks[0][2] > 0:
        sections.append(("(preamble)", 0, 1, marks[0][2]))
    for idx, (title, level, start) in enumerate(marks):
        end = marks[idx + 1][2] if idx + 1 < len(marks) else len(lines)
        sections.append((title, level, start + 1, max(end, start + 1)))
    return sections


def extract_rst_references(prose: str) -> tuple[list[str], list[str]]:
    refs: set[str] = set()

    for m in _ROLE.finditer(prose):
        if m.group("role") not in _CODE_ROLES:
            continue
        target = m.group("target").strip()
        # ":func:`display name <real.target>`" - the target is what matters
        if "<" in target and target.endswith(">"):
            target = target[target.index("<") + 1: -1]
        refs.add(target.lstrip("~.").rstrip("()"))

    for m in _DOUBLE_TICK.finditer(prose):
        tok = m.group(1).strip()
        if 1 < len(tok) <= 80 and " " not in tok:
            refs.add(tok.rstrip("()"))

    base_refs, links = extract_references(prose)
    refs.update(base_refs)

    links += [m.group("url") for m in _RST_LINK.finditer(prose)]
    links += [m.group("url") for m in _RST_TARGET.finditer(prose)]

    cleaned = {r.strip("`").rstrip(".,;:()[]") for r in refs}
    return sorted(x for x in cleaned if x), sorted(set(links))


def parse_rst(rel_path: str, text: str) -> list[DocUnit]:
    lines = text.splitlines()
    masked = mask_rst_blocks(text).splitlines()
    units: list[DocUnit] = []

    for title, level, start, end in _sections(text):
        body = "\n".join(lines[start - 1:end]).strip()
        if not body:
            continue
        prose = "\n".join(masked[start - 1:end])
        refs, links = extract_rst_references(prose)
        units.append(
            DocUnit(
                id=f"{rel_path}#{_slug(title)}",
                path=rel_path,
                heading=title,
                level=level,
                text=body,
                line_start=start,
                line_end=end,
                code_refs=refs,
                links=links,
            )
        )

    seen: dict[str, int] = {}
    for u in units:
        n = seen.get(u.id, 0)
        seen[u.id] = n + 1
        if n:
            u.id = f"{u.id}-{n + 1}"
    return units
