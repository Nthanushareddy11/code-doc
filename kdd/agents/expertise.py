"""Expertise Risk Agent.

Computes a per-file bus factor from authorship concentration, then raises a
finding where knowledge redundancy is low. Two departures from the standard
truck-factor formulation:

  1. Authorship is decayed by recency, so a contributor who last touched a file
     three years ago contributes less redundancy than one active last month.
  2. Inactive contributors (no commit within the inactivity window) are
     excluded from the surviving-knowledge count, which is what turns a
     historical statistic into a forward-looking risk signal.

Only commit metadata is used. No HR or personally identifiable data is read;
"departure" is inferred solely from commit inactivity.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone

from ..ingest.graph import KnowledgeGraph
from ..ingest.repo import RepoSnapshot
from ..models import Finding, Signal

HALF_LIFE_DAYS = 365.0


@dataclass
class FileOwnership:
    path: str
    bus_factor: int
    active_bus_factor: int
    top_share: float
    total_authors: int
    active_authors: int
    primary: str | None


def _decay(last: datetime | None, now: datetime) -> float:
    if last is None:
        return 0.5
    age = max((now - last).total_seconds() / 86400.0, 0.0)
    return 0.5 ** (age / HALF_LIFE_DAYS)


class ExpertiseAgent:
    name = "expertise_risk"

    def __init__(
        self,
        coverage: float = 0.5,
        concentration: float = 0.85,
        min_commits: int = 3,
    ) -> None:
        # Bus factor 1 is the norm rather than the exception, so thresholding
        # on it alone flags every file. Risk is instead defined by how many
        # ACTIVE contributors remain and how concentrated the history is.
        self.coverage = coverage
        self.concentration = concentration
        self.min_commits = min_commits
        self.ownership: dict[str, FileOwnership] = {}

    def _risk(self, own: "FileOwnership") -> tuple[float, str] | None:
        if own.active_authors == 0:
            return 1.0, "no active contributor remains"
        if own.active_authors == 1 and own.total_authors == 1:
            return 0.85, "only one person has ever touched this file, and no other is active"
        if own.active_authors == 1:
            return 0.75, (
                f"one active contributor remains of {own.total_authors} "
                f"in the file history"
            )
        if own.top_share >= self.concentration:
            return round(0.45 + 0.3 * own.top_share, 4), (
                f"{own.top_share:.0%} of recent knowledge sits with one contributor"
            )
        return None

    def _ownership(self, kg: KnowledgeGraph, snap: RepoSnapshot) -> dict[str, FileOwnership]:
        now = datetime.now(timezone.utc)
        out: dict[str, FileOwnership] = {}

        for path in set(snap.code_files) | set(snap.doc_files):
            fh = snap.file_history(path)
            if not fh.authors:
                continue

            weights: dict[str, float] = {}
            for email, n_commits in fh.author_commits.items():
                if email not in snap.contributors:
                    continue
                # Ownership weight is per-file commit volume, decayed by how
                # long ago that author last touched THIS file.
                w = math.log1p(n_commits) * _decay(fh.author_last.get(email), now)
                if w > 0:
                    weights[email] = w
            if not weights:
                continue

            total = sum(weights.values())
            ranked = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)

            def factor(pairs: list[tuple[str, float]], denom: float) -> int:
                if denom <= 0:
                    return 0
                acc, n = 0.0, 0
                for _, w in pairs:
                    acc += w
                    n += 1
                    if acc / denom >= self.coverage:
                        break
                return n

            bus = factor(ranked, total)
            active_pairs = [
                (e, w) for e, w in ranked if snap.contributors[e].is_active
            ]
            active_total = sum(w for _, w in active_pairs)
            active_bus = factor(active_pairs, active_total) if active_pairs else 0

            out[path] = FileOwnership(
                path=path,
                bus_factor=bus,
                active_bus_factor=active_bus,
                top_share=round(ranked[0][1] / total, 4),
                total_authors=len(ranked),
                active_authors=len(active_pairs),
                primary=ranked[0][0],
            )
        return out

    def run(self, kg: KnowledgeGraph, snap: RepoSnapshot) -> list[Finding]:
        if not snap.contributors:
            self.ownership = {}
            return []

        self.ownership = self._ownership(kg, snap)
        findings: list[Finding] = []

        for path, own in self.ownership.items():
            risk = self._risk(own)
            if risk is None:
                continue
            # Thin history makes a *concentration* judgement unreliable, but an
            # orphaned file is a risk however few commits it has - a file only
            # ever touched by someone who left is the case that matters most.
            fh = snap.file_history(path)
            if fh.commits < self.min_commits and own.active_authors > 0:
                continue
            severity, note = risk

            person = snap.contributors.get(own.primary or "")
            findings.append(
                Finding(
                    id=f"bus:{path}",
                    signal=Signal.EXPERTISE_RISK,
                    subject_id=path,
                    description=(
                        f"{path}: {note} "
                        f"(active bus factor {own.active_bus_factor})"
                    ),
                    severity=severity,
                    confidence=0.7 if own.total_authors > 1 else 0.55,
                    evidence=(
                        f"{own.total_authors} contributor(s) in history, "
                        f"{own.active_authors} active in the last "
                        f"{snap.inactivity_days} days"
                        + (f"; primary: {person.name}" if person else "")
                    ),
                )
            )
        return findings

    def metrics(self) -> dict[str, object]:
        if not self.ownership:
            return {"files_scored": 0}
        vals = [o.active_bus_factor for o in self.ownership.values()]
        at_risk = sum(1 for o in self.ownership.values() if self._risk(o) is not None)
        return {
            "files_scored": len(vals),
            "mean_active_bus_factor": round(sum(vals) / len(vals), 3),
            "mean_active_authors": round(
                sum(o.active_authors for o in self.ownership.values()) / len(vals), 3
            ),
            "files_at_risk": at_risk,
            "at_risk_rate": round(at_risk / len(vals), 4),
            "orphaned_files": sum(
                1 for o in self.ownership.values() if o.active_authors == 0
            ),
        }
