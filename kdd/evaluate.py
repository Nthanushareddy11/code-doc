"""Evaluation harness.

Real repositories carry no staleness labels, so precision cannot be measured on
them directly. Evaluation therefore runs on two tiers:

  labelled tier    the synthetic fixture, where every seeded defect has an
                   answer key, giving precision and recall
  unlabelled tier  real repositories, giving throughput, suppression rate and
                   resolution rate, which need no labels

Two ablations are reported, because both are claims the design makes:

  criticality      does the criticality prior improve the ordering?
  threshold sweep  where does the relevance floor trade recall for precision?

Documentation signals are scored separately from the expertise signal. The
fixture has only three contributors, so bus-factor precision is not meaningful
on it; only recall of the seeded orphaned file is reported.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .models import Finding, Signal
from .pipeline import AnalysisResult, Pipeline
from .scoring import ScoringConfig

DOC_SIGNALS = {
    Signal.CLAIM_VIOLATION,
    Signal.REFERENCE_ROT,
    Signal.FRESHNESS,
    Signal.CONTRADICTION,
}


@dataclass
class PRF:
    tp: int = 0
    fp: int = 0
    fn: int = 0

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 0.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0

    def as_dict(self) -> dict[str, float | int]:
        return {
            "tp": self.tp, "fp": self.fp, "fn": self.fn,
            "precision": round(self.precision, 4),
            "recall": round(self.recall, 4),
            "f1": round(self.f1, 4),
        }


def _matches(finding: Finding, expected: dict) -> bool:
    """A finding satisfies an expected defect if kind and subject both align."""
    if expected["kind"] not in ("any", finding.signal.value):
        return False
    subject = expected["subject"].lower()
    haystack = " ".join(
        [finding.subject_id, finding.description, finding.evidence]
    ).lower()
    return subject in haystack


def score_against_key(
    result: AnalysisResult, key: dict, signals: set[Signal] | None = None
) -> tuple[PRF, list[dict]]:
    """Match surfaced findings to the answer key."""
    signals = signals or DOC_SIGNALS
    surfaced = [f for f in result.findings if f.signal in signals]
    expected = [e for e in key["positives"]
                if e["kind"] == "any" or Signal(e["kind"]) in signals]

    prf = PRF()
    matched_findings: set[str] = set()
    detail: list[dict] = []

    for exp in expected:
        hits = [f for f in surfaced if _matches(f, exp)]
        if hits:
            prf.tp += 1
            matched_findings.update(f.id for f in hits)
            detail.append({"expected": exp["subject"], "kind": exp["kind"],
                           "found": True, "matched_by": hits[0].id})
        else:
            prf.fn += 1
            detail.append({"expected": exp["subject"], "kind": exp["kind"],
                           "found": False, "matched_by": None})

    prf.fp = sum(1 for f in surfaced if f.id not in matched_findings)
    return prf, detail


def _run(repo: str, min_score: float, use_criticality: bool = True) -> AnalysisResult:
    cfg = ScoringConfig(min_score=min_score, use_criticality=use_criticality)
    return Pipeline(scoring=cfg).run(repo)


def evaluate_fixture(repo: str, min_score: float = 0.05) -> dict[str, Any]:
    """Full labelled evaluation on the fixture, including both ablations."""
    key_path = Path(repo) / "ANSWER_KEY.json"
    if not key_path.exists():
        raise FileNotFoundError(f"no ANSWER_KEY.json in {repo}")
    key = json.loads(key_path.read_text())

    result = _run(repo, min_score)
    doc_prf, doc_detail = score_against_key(result, key, DOC_SIGNALS)
    exp_prf, exp_detail = score_against_key(result, key, {Signal.EXPERTISE_RISK})

    # true-negative check: sections listed as accurate must not be surfaced
    negatives = key.get("negatives", [])
    leaked = []
    for neg in negatives:
        for f in result.findings:
            if f.signal in DOC_SIGNALS and neg["subject"].lower() in f.subject_id.lower():
                leaked.append({"subject": neg["subject"], "finding": f.id})

    # ablation 1: criticality on/off
    no_crit = _run(repo, min_score, use_criticality=False)
    nc_prf, _ = score_against_key(no_crit, key, DOC_SIGNALS)

    # ablation 2: relevance threshold sweep
    sweep = []
    for t in [0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30]:
        r = _run(repo, t)
        prf, _ = score_against_key(r, key, DOC_SIGNALS)
        sweep.append({
            "min_score": t,
            "surfaced": len([f for f in r.findings if f.signal in DOC_SIGNALS]),
            "suppression_rate": r.suppression_rate,
            **prf.as_dict(),
        })

    return {
        "repo": repo,
        "seeded_defects": len(key["positives"]),
        "raw_findings": len(result.findings_all),
        "surfaced_findings": len(result.findings),
        "suppression_rate": result.suppression_rate,
        "documentation_signals": doc_prf.as_dict(),
        "expertise_signal_recall": {
            "recall": round(exp_prf.recall, 4),
            "tp": exp_prf.tp, "fn": exp_prf.fn,
            "note": "precision not measured: three contributors is too few to label",
        },
        "true_negative_leaks": leaked,
        "per_defect": doc_detail + exp_detail,
        "ablation_criticality": {
            "with": doc_prf.as_dict(),
            "without": nc_prf.as_dict(),
        },
        "threshold_sweep": sweep,
        "metrics": result.metrics,
        "timings": result.timings,
    }


def evaluate_unlabelled(repo: str, min_score: float = 0.05) -> dict[str, Any]:
    """Label-free measurements that hold on any real repository."""
    result = _run(repo, min_score)
    m = result.metrics
    return {
        "repo": repo,
        "files": m["files"],
        "graph": m["graph"],
        "doc_link_coverage": m["doc_linking"]["coverage"],
        "link_strategy": {
            k: v for k, v in m["doc_linking"].items() if k.startswith("by_")
        },
        "claims": m["drift"].get("claims", 0),
        "typed_sentence_rate": m["drift"].get("typed_sentence_rate", 0),
        "resolution_rate": m["drift"].get("resolution_rate", 0),
        "violation_rate": m["drift"].get("violation_rate", 0),
        "review_queue": m["review_queue"],
        "raw_findings": len(result.findings_all),
        "surfaced_findings": len(result.findings),
        "suppression_rate": result.suppression_rate,
        "by_signal_raw": result.by_signal(),
        "by_signal_surfaced": result.by_signal(result.findings),
        "expertise": m["expertise"],
        "total_seconds": result.timings["total"],
        "min_per_10k_loc": m.get("throughput_min_per_10k_loc"),
    }


def run_evaluation(repos: list[str], min_score: float = 0.05) -> dict[str, Any]:
    labelled, unlabelled = [], []
    for repo in repos:
        if (Path(repo) / "ANSWER_KEY.json").exists():
            labelled.append(evaluate_fixture(repo, min_score))
        unlabelled.append(evaluate_unlabelled(repo, min_score))
    return {"labelled": labelled, "unlabelled": unlabelled, "min_score": min_score}


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def format_evaluation(report: dict[str, Any]) -> str:
    lines: list[str] = []
    a = lines.append
    a("# Evaluation Report")
    a("")

    for lab in report["labelled"]:
        a(f"## Labelled evaluation — `{lab['repo']}`")
        a("")
        a(f"Seeded defects: {lab['seeded_defects']}. "
          f"Raw findings {lab['raw_findings']}, surfaced {lab['surfaced_findings']} "
          f"({lab['suppression_rate']:.1%} suppressed).")
        a("")
        d = lab["documentation_signals"]
        a("### Documentation signals (freshness, reference rot, contradiction, claim violation)")
        a("")
        a("| Metric | Value |")
        a("| --- | ---: |")
        a(f"| True positives | {d['tp']} |")
        a(f"| False positives | {d['fp']} |")
        a(f"| False negatives | {d['fn']} |")
        a(f"| Precision | {d['precision']:.3f} |")
        a(f"| Recall | {d['recall']:.3f} |")
        a(f"| F1 | {d['f1']:.3f} |")
        a("")
        e = lab["expertise_signal_recall"]
        a(f"Expertise signal recall: {e['recall']:.3f} "
          f"({e['tp']} of {e['tp'] + e['fn']} seeded). {e['note']}.")
        a("")
        a(f"True-negative leaks (accurate sections wrongly flagged): "
          f"{len(lab['true_negative_leaks'])}")
        a("")

        a("### Ablation 1 — criticality prior")
        a("")
        a("| Configuration | Precision | Recall | F1 |")
        a("| --- | ---: | ---: | ---: |")
        for label, v in (("With criticality", lab["ablation_criticality"]["with"]),
                         ("Without criticality", lab["ablation_criticality"]["without"])):
            a(f"| {label} | {v['precision']:.3f} | {v['recall']:.3f} | {v['f1']:.3f} |")
        a("")

        a("### Ablation 2 — relevance threshold sweep")
        a("")
        a("| min_score | Surfaced | Suppressed | Precision | Recall | F1 |")
        a("| ---: | ---: | ---: | ---: | ---: | ---: |")
        for row in lab["threshold_sweep"]:
            a(f"| {row['min_score']:.2f} | {row['surfaced']} | "
              f"{row['suppression_rate']:.1%} | {row['precision']:.3f} | "
              f"{row['recall']:.3f} | {row['f1']:.3f} |")
        a("")

        a("### Per-defect outcome")
        a("")
        a("| Seeded defect | Signal | Detected |")
        a("| --- | --- | :---: |")
        for row in lab["per_defect"]:
            a(f"| `{row['expected']}` | {row['kind']} | "
              f"{'yes' if row['found'] else 'no'} |")
        a("")

    a("## Unlabelled evaluation")
    a("")
    a("| Repository | LOC | Doc units | Link coverage | Claims | Resolution | "
      "Raw | Surfaced | Suppressed | min/10k LOC |")
    a("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for u in report["unlabelled"]:
        name = Path(u["repo"]).name
        a(f"| {name} | {u['files']['loc']:,} | {u['graph']['doc_units']} | "
          f"{u['doc_link_coverage']:.1%} | {u['claims']} | "
          f"{u['resolution_rate']:.1%} | {u['raw_findings']} | "
          f"{u['surfaced_findings']} | {u['suppression_rate']:.1%} | "
          f"{u['min_per_10k_loc'] if u['min_per_10k_loc'] is not None else '-'} |")
    a("")

    a("### Link strategy contribution")
    a("")
    a("| Repository | by path | by symbol | by module | by lexical |")
    a("| --- | ---: | ---: | ---: | ---: |")
    for u in report["unlabelled"]:
        s = u["link_strategy"]
        a(f"| {Path(u['repo']).name} | {s.get('by_path', 0)} | "
          f"{s.get('by_symbol', 0)} | {s.get('by_module', 0)} | "
          f"{s.get('by_lexical', 0)} |")
    a("")
    return "\n".join(lines)
