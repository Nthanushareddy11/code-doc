"""Composite decay scoring.

The three detection agents emit findings on incompatible scales. This module
normalises them and folds in a criticality prior derived from the graph, so the
output is an ordering rather than a flat list.

    score(f) = severity(f) x confidence(f) x weight(signal) x criticality(subject)

Criticality is a property of the *subject*, not the finding, and is computed
once per artifact:

    criticality = 0.45 * centrality + 0.35 * churn + 0.20 * doc_coupling

  centrality    normalised in-degree over import edges - how many modules
                depend on this code
  churn         normalised commit count - how often it changes, and therefore
                how quickly its documentation goes out of date
  doc_coupling  how many doc units describe it - documentation that many
                readers rely on costs more when wrong

Weights are exposed rather than hard-coded so the ablation in evaluate.py can
vary them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .ingest.graph import KnowledgeGraph
from .models import Finding, RemediationAction, Signal

DEFAULT_SIGNAL_WEIGHTS: dict[Signal, float] = {
    Signal.CLAIM_VIOLATION: 1.00,   # verified against ground truth
    Signal.REFERENCE_ROT: 0.90,     # deterministic, high precision
    Signal.EXPERTISE_RISK: 0.75,
    Signal.CONTRADICTION: 0.90,     # deterministic conflict between two stated values
    Signal.FRESHNESS: 0.55,         # weakest evidence, most numerous
}

CRITICALITY_WEIGHTS = {"centrality": 0.45, "churn": 0.35, "doc_coupling": 0.20}


def _normalise(values: dict[str, float]) -> dict[str, float]:
    """Log-scale then min-max, so a few very large values do not flatten the rest."""
    if not values:
        return {}
    logged = {k: math.log1p(max(v, 0.0)) for k, v in values.items()}
    lo, hi = min(logged.values()), max(logged.values())
    if hi - lo < 1e-9:
        return {k: 0.5 for k in logged}
    return {k: (v - lo) / (hi - lo) for k, v in logged.items()}


@dataclass
class ScoringConfig:
    signal_weights: dict[Signal, float] = field(
        default_factory=lambda: dict(DEFAULT_SIGNAL_WEIGHTS)
    )
    criticality_weights: dict[str, float] = field(
        default_factory=lambda: dict(CRITICALITY_WEIGHTS)
    )
    min_score: float = 0.05          # relevance floor, suppresses noise
    use_criticality: bool = True


class CriticalityIndex:
    """Per-artifact criticality prior computed once from the graph."""

    def __init__(self, kg: KnowledgeGraph, weights: dict[str, float] | None = None):
        self.kg = kg
        self.w = weights or dict(CRITICALITY_WEIGHTS)
        self._scores: dict[str, float] = {}
        self._components: dict[str, dict[str, float]] = {}
        self._build()

    def _build(self) -> None:
        kg = self.kg

        centrality_raw: dict[str, float] = {}
        churn_raw: dict[str, float] = {}
        coupling_raw: dict[str, float] = {}

        for eid, e in kg.entities.items():
            deps = sum(
                1 for _, _, d in kg.g.in_edges(eid, data=True)
                if d.get("rel") == "imports"
            )
            centrality_raw[eid] = float(deps)
            churn_raw[eid] = float(e.commit_count)
            coupling_raw[eid] = float(len(kg.describing_docs(eid)))

        for did, doc in kg.docs.items():
            targets = kg.described_entities(did)
            centrality_raw[did] = max(
                (centrality_raw.get(t, 0.0) for t in targets), default=0.0
            )
            churn_raw[did] = float(doc.commit_count)
            coupling_raw[did] = float(len(targets))

        for path in kg.nodes_of_kind("file"):
            members = [e for e in kg.entities.values() if e.path == path]
            centrality_raw.setdefault(path, 0.0)
            churn_raw[path] = float(max((m.commit_count for m in members), default=0))
            coupling_raw[path] = float(
                sum(len(kg.describing_docs(m.id)) for m in members)
            )

        cen, chu, cou = (
            _normalise(centrality_raw),
            _normalise(churn_raw),
            _normalise(coupling_raw),
        )
        for key in set(cen) | set(chu) | set(cou):
            comp = {
                "centrality": cen.get(key, 0.0),
                "churn": chu.get(key, 0.0),
                "doc_coupling": cou.get(key, 0.0),
            }
            self._components[key] = comp
            self._scores[key] = sum(self.w[k] * comp[k] for k in self.w)

    def score(self, subject_id: str) -> float:
        if subject_id in self._scores:
            return self._scores[subject_id]
        # fall back to the containing file when the exact node is unknown
        head = subject_id.split("#")[0].split("::")[0]
        return self._scores.get(head, 0.35)

    def components(self, subject_id: str) -> dict[str, float]:
        return self._components.get(subject_id, {})

    def top(self, n: int = 10) -> list[tuple[str, float]]:
        return sorted(self._scores.items(), key=lambda kv: kv[1], reverse=True)[:n]


def score_findings(
    findings: list[Finding],
    kg: KnowledgeGraph,
    config: ScoringConfig | None = None,
) -> list[Finding]:
    """Attach criticality and composite score to each finding, then rank."""
    cfg = config or ScoringConfig()
    index = CriticalityIndex(kg, cfg.criticality_weights)

    for f in findings:
        crit = index.score(f.subject_id) if cfg.use_criticality else 1.0
        weight = cfg.signal_weights.get(f.signal, 0.5)
        f.criticality = round(crit, 4)
        f.score = round(f.severity * f.confidence * weight * crit, 6)

    findings.sort(key=lambda f: f.score, reverse=True)
    return findings


def filter_relevant(findings: list[Finding], cfg: ScoringConfig | None = None) -> list[Finding]:
    """Suppress findings below the relevance floor.

    Detection is not the binding constraint; relevance is. Reporting every
    signal trains a team to ignore the report, so anything scoring below the
    floor is counted but not surfaced.
    """
    cfg = cfg or ScoringConfig()
    return [f for f in findings if f.score >= cfg.min_score]


# --------------------------------------------------------------------------
# Remediation planning
# --------------------------------------------------------------------------

_ACTION_TEMPLATES = {
    Signal.CLAIM_VIOLATION: (
        "Correct the {detail} statement in this section to match the code.", "low"
    ),
    Signal.REFERENCE_ROT: (
        "Update or remove the dead references in this section.", "low"
    ),
    Signal.CONTRADICTION: (
        "Reconcile the conflicting values and state the fact in one place.", "medium"
    ),
    Signal.FRESHNESS: (
        "Review this section against the code that changed and re-document it.", "medium"
    ),
    Signal.EXPERTISE_RISK: (
        "Pair a second active contributor onto this file and record a walkthrough.", "high"
    ),
}


def plan_remediation(
    findings: list[Finding], kg: KnowledgeGraph, snap=None, limit: int = 25
) -> list[RemediationAction]:
    """Turn ranked findings into owner-assigned, effort-estimated actions."""
    actions: list[RemediationAction] = []

    for rank, f in enumerate(findings[:limit], start=1):
        template, effort = _ACTION_TEMPLATES.get(
            f.signal, ("Review this item.", "medium")
        )
        detail = f.signal.value.replace("_", " ")
        action = template.format(detail=detail)

        target = f.subject_id
        owner = None
        if snap is not None:
            path = target.split("#")[0].split("::")[0]
            fh = snap.file_history(path)
            candidates = [
                snap.contributors[e] for e in fh.authors
                if e in snap.contributors and snap.contributors[e].is_active
            ]
            if candidates:
                owner = max(candidates, key=lambda c: c.commits).name

        actions.append(
            RemediationAction(
                rank=rank,
                finding_id=f.id,
                target=target,
                action=action,
                rationale=f.description,
                suggested_owner=owner,
                effort=effort,
                score=f.score,
            )
        )
    return actions
