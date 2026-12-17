"""Naive baselines.

A detection score means nothing without a reference point. These are the two
cheapest things a team could do instead of building this system, implemented
against the same interface and scored by the same harness:

  B1  freshness-by-mtime   flag every documentation file older than the newest
                           code file. No graph, no linking, no verification -
                           the heuristic most people reach for first.
  B2  flag-everything      flag every documentation section. Establishes the
                           precision floor: whatever a detector achieves must
                           beat simply reporting the whole corpus.

Both emit Finding objects, so `dataset/score.py` scores them without changes.
"""

from __future__ import annotations

from datetime import datetime, timezone

from .ingest.code_parser import ingest_code
from .ingest.doc_parser import ingest_docs
from .ingest.graph import build_graph
from .ingest.repo import load_repo
from .models import Finding, Signal
from .pipeline import AnalysisResult


class BaselineResult(AnalysisResult):
    """AnalysisResult with no fusion applied; every finding is surfaced."""


def _shell(repo_path: str):
    snap = load_repo(repo_path)
    entities, gt = ingest_code(snap)
    docs = ingest_docs(snap)
    kg = build_graph(snap, entities, docs, gt)
    return snap, kg, gt


def _wrap(repo_path: str, snap, kg, gt, findings: list[Finding],
          name: str) -> AnalysisResult:
    for f in findings:
        f.score = f.severity * f.confidence
    findings.sort(key=lambda f: f.score, reverse=True)
    return AnalysisResult(
        repo=str(snap.root), head=snap.head, graph=kg, snapshot=snap,
        ground_truth=gt, findings_all=list(findings), findings=list(findings),
        actions=[], metrics={"baseline": name}, timings={"total": 0.0},
    )


def baseline_freshness_mtime(repo_path: str) -> AnalysisResult:
    """B1: flag any document older than the most recently changed code file."""
    snap, kg, gt = _shell(repo_path)

    newest = None
    for path in snap.code_files:
        ts = snap.file_history(path).last_modified
        if ts and (newest is None or ts > newest):
            newest = ts
    if newest is None:
        newest = datetime.now(timezone.utc)

    findings: list[Finding] = []
    for doc_id, doc in kg.docs.items():
        if doc.last_modified is None or doc.last_modified >= newest:
            continue
        lag = (newest - doc.last_modified).total_seconds() / 86400.0
        findings.append(Finding(
            id=f"b1:{doc_id}", signal=Signal.FRESHNESS, subject_id=doc_id,
            description=(f"'{doc.heading}' in {doc.path} predates the most "
                         f"recent code change by {lag:.0f} days"),
            severity=min(1.0, lag / 90.0), confidence=1.0,
            evidence="mtime comparison only; no link to the code it describes",
        ))
    return _wrap(repo_path, snap, kg, gt, findings, "freshness_mtime")


def baseline_flag_all(repo_path: str) -> AnalysisResult:
    """B2: flag every documentation section. The precision floor."""
    snap, kg, gt = _shell(repo_path)
    findings = [
        Finding(
            id=f"b2:{doc_id}", signal=Signal.FRESHNESS, subject_id=doc_id,
            description=f"'{doc.heading}' in {doc.path} may be out of date",
            severity=0.5, confidence=1.0, evidence="flagged unconditionally",
        )
        for doc_id, doc in kg.docs.items()
    ]
    return _wrap(repo_path, snap, kg, gt, findings, "flag_all")


BASELINES = {
    "B1": ("Freshness by mtime", baseline_freshness_mtime),
    "B2": ("Flag everything", baseline_flag_all),
}
