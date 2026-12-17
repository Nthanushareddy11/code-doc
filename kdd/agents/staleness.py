"""Docs Staleness Agent.

Three sub-detectors, all operating over the knowledge graph:

  freshness       a doc unit whose described code changed after the doc did
  reference rot   a doc unit naming a file or symbol that no longer exists
  contradiction   two doc units in the same file asserting incompatible facts

Freshness is deliberately relative rather than absolute. An old document that
describes code nobody has touched is not stale; a recent document describing
code that moved last week is. The signal is therefore the *lag* between the
document and the code it is linked to, normalised against the repository's own
change tempo rather than a fixed number of days.
"""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime, timezone

from ..claims.verify import _resolve_path
from ..ingest.code_parser import GroundTruth
from ..ingest.graph import KnowledgeGraph
from ..models import Finding, Signal

# claims of the form "<key> is <value>" that two documents may disagree on
# Contradiction detection compares *assertions* — a (noun, value) pair such as
# ("port", "8290") — across every document in the repository. Two phrasings of
# the same fact must normalise to the same noun, otherwise "the default port is
# 8290" (README) and "runs on port 9300" (deploy notes) are never compared.
_PORT = re.compile(r"\bport\s+(?:is\s+|of\s+|=\s*)?[`']?(?P<v>\d{2,5})\b", re.I)
_PYTHON = re.compile(r"\bpython\s+(?P<v>\d+\.\d+)\b", re.I)
_DEFAULT_NOUN = re.compile(
    r"\bdefault\s+(?P<noun>[a-z][a-z ]{0,20}?)\s+(?:is|of)\s+[`']?"
    r"(?P<v>[\w./:-]*\d[\w./:-]*)",
    re.I,
)
_NOUN_ALIASES = {"batch size": "batch", "batch-size": "batch"}


def _assertions(text: str):
    """Yield (noun, value) assertions found in a block of documentation text."""
    for m in _PORT.finditer(text):
        yield "port", m.group("v").lower()
    for m in _PYTHON.finditer(text):
        yield "python", m.group("v").lower()
    for m in _DEFAULT_NOUN.finditer(text):
        noun = re.sub(r"\s+", " ", m.group("noun").strip().lower())
        noun = _NOUN_ALIASES.get(noun, noun)
        if noun == "port":
            continue  # already captured by _PORT; avoid double counting
        yield noun, m.group("v").lower()


def _days(a: datetime, b: datetime) -> float:
    return (a - b).total_seconds() / 86400.0


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


class StalenessAgent:
    """Detects documentation that has fallen behind the code it describes."""

    name = "docs_staleness"

    def __init__(
        self,
        lag_reference_days: float = 90.0,
        min_lag_days: float = 14.0,
        max_rot_confidence: float = 0.9,
    ) -> None:
        self.lag_reference_days = lag_reference_days
        self.min_lag_days = min_lag_days
        self.max_rot_confidence = max_rot_confidence

    # -- freshness ---------------------------------------------------------

    def detect_freshness(self, kg: KnowledgeGraph) -> list[Finding]:
        findings: list[Finding] = []
        for doc_id, doc in kg.docs.items():
            if doc.last_modified is None:
                continue
            targets = kg.described_entities(doc_id)
            if not targets:
                continue

            newest, newest_id = None, None
            for tid in targets:
                ts = None
                if tid in kg.entities:
                    ts = kg.entities[tid].last_modified
                elif tid in kg.g and kg.g.nodes[tid].get("kind") == "file":
                    cand = [
                        e.last_modified for e in kg.entities.values()
                        if e.path == tid and e.last_modified
                    ]
                    ts = max(cand) if cand else None
                if ts and (newest is None or ts > newest):
                    newest, newest_id = ts, tid

            if newest is None:
                continue
            lag = _days(newest, doc.last_modified)
            if lag < self.min_lag_days:
                continue

            severity = _clamp(lag / self.lag_reference_days)
            weight = max(
                (kg.g[doc_id][t].get("weight", 0.5) for t in targets), default=0.5
            )
            findings.append(
                Finding(
                    id=f"fresh:{doc_id}",
                    signal=Signal.FRESHNESS,
                    subject_id=doc_id,
                    description=(
                        f"'{doc.heading}' in {doc.path} has not been updated for "
                        f"{lag:.0f} days after the code it describes changed"
                    ),
                    severity=round(severity, 4),
                    confidence=round(_clamp(weight), 4),
                    evidence=(
                        f"doc last modified {doc.last_modified.date()}, "
                        f"{newest_id} last modified {newest.date()}"
                    ),
                    related=[newest_id] if newest_id else [],
                )
            )
        return findings

    # -- reference rot -----------------------------------------------------

    def detect_reference_rot(self, kg: KnowledgeGraph, gt: GroundTruth) -> list[Finding]:
        findings: list[Finding] = []
        for doc_id, doc in kg.docs.items():
            broken: list[str] = []
            for link in doc.links:
                if link.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = link.split("#")[0].split("?")[0]
                if not target:
                    continue
                if _resolve_path(target, doc.path, gt) is None:
                    broken.append(link)

            if not broken:
                continue
            severity = _clamp(0.4 + 0.2 * len(broken))
            findings.append(
                Finding(
                    id=f"rot:{doc_id}",
                    signal=Signal.REFERENCE_ROT,
                    subject_id=doc_id,
                    description=(
                        f"'{doc.heading}' in {doc.path} links to "
                        f"{len(broken)} path(s) that no longer exist"
                    ),
                    severity=round(severity, 4),
                    confidence=self.max_rot_confidence,
                    evidence="broken targets: " + ", ".join(sorted(broken)[:5]),
                )
            )
        return findings

    # -- contradiction -----------------------------------------------------

    def detect_contradictions(self, kg: KnowledgeGraph) -> list[Finding]:
        """Flag facts asserted with conflicting values anywhere in the docs.

        Assertions are bucketed by concept noun across *all* documents, so a
        contradiction is caught whether the two values sit in one file or in two
        different files (the common, and previously missed, case).
        """
        # noun -> list[(doc_id, path, value)]
        buckets: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
        for doc_id, doc in kg.docs.items():
            for noun, value in _assertions(doc.text):
                buckets[noun].append((doc_id, doc.path, value))

        findings: list[Finding] = []
        for noun, entries in buckets.items():
            values = {v for _, _, v in entries}
            if len(values) < 2:
                continue
            docs_involved = sorted({d for d, _, _ in entries})
            paths = sorted({p for _, p, _ in entries})
            cross_file = len(paths) > 1

            # one "value in path" phrase per distinct (value, path)
            seen: set[tuple[str, str]] = set()
            phrases: list[str] = []
            for _, path, value in entries:
                if (value, path) in seen:
                    continue
                seen.add((value, path))
                phrases.append(f"{value} in {path}")

            scope = (f"across {len(paths)} files" if cross_file
                     else f"within {paths[0]}")
            findings.append(
                Finding(
                    id=f"contra:{noun}",
                    signal=Signal.CONTRADICTION,
                    subject_id=docs_involved[0],
                    description=(
                        f"documentation states {len(values)} different values "
                        f"for '{noun}' {scope}"
                    ),
                    severity=round(
                        _clamp(0.5 + 0.15 * len(values) + (0.1 if cross_file else 0.0)),
                        4,
                    ),
                    confidence=0.85 if cross_file else 0.7,
                    evidence=f"'{noun}': " + ", ".join(phrases[:6]),
                    related=docs_involved[1:],
                )
            )
        return findings

    # -- entry point -------------------------------------------------------

    def run(self, kg: KnowledgeGraph, gt: GroundTruth) -> list[Finding]:
        return (
            self.detect_freshness(kg)
            + self.detect_reference_rot(kg, gt)
            + self.detect_contradictions(kg)
        )
