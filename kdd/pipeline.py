"""Pipeline orchestration.

Sequences ingestion, the three detection agents, fusion and planning, and
returns a single AnalysisResult carrying every metric needed for the report and
the evaluation harness.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from .agents.drift import DriftAgent
from .agents.expertise import ExpertiseAgent
from .agents.remediation import RemediationAgent
from .agents.staleness import StalenessAgent
from .ingest.code_parser import GroundTruth, ingest_code
from .ingest.doc_parser import ingest_docs
from .ingest.graph import KnowledgeGraph, build_graph
from .ingest.repo import RepoSnapshot, load_repo
from .models import DraftedFix, Finding, RemediationAction, Signal, Ticket
from .scoring import ScoringConfig, filter_relevant, score_findings


@dataclass
class AnalysisResult:
    repo: str
    head: str
    graph: KnowledgeGraph
    snapshot: RepoSnapshot
    ground_truth: GroundTruth
    findings_all: list[Finding]
    findings: list[Finding]
    actions: list[RemediationAction]
    fixes: list[DraftedFix] = field(default_factory=list)
    tickets: list[Ticket] = field(default_factory=list)
    patch: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)
    timings: dict[str, float] = field(default_factory=dict)

    @property
    def suppression_rate(self) -> float:
        n = len(self.findings_all)
        return round(1 - len(self.findings) / n, 4) if n else 0.0

    def by_signal(self, findings: list[Finding] | None = None) -> dict[str, int]:
        src = self.findings_all if findings is None else findings
        out: dict[str, int] = {}
        for f in src:
            out[f.signal.value] = out.get(f.signal.value, 0) + 1
        return dict(sorted(out.items()))

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo": self.repo,
            "head": self.head,
            "graph": self.graph.summary(),
            "metrics": self.metrics,
            "timings": self.timings,
            "findings_raw": len(self.findings_all),
            "findings_surfaced": len(self.findings),
            "suppression_rate": self.suppression_rate,
            "findings_by_signal_raw": self.by_signal(),
            "findings_by_signal_surfaced": self.by_signal(self.findings),
            "findings": [f.to_dict() for f in self.findings],
            "actions": [a.to_dict() for a in self.actions],
            "fixes": [x.to_dict() for x in self.fixes],
            "tickets": [t.to_dict() for t in self.tickets],
            "patch": self.patch,
        }


class Pipeline:
    def __init__(
        self,
        scoring: ScoringConfig | None = None,
        inactivity_days: int = 180,
        extractor=None,
        use_llm: bool = False,
        llm_client=None,
    ) -> None:
        self.scoring = scoring or ScoringConfig()
        self.inactivity_days = inactivity_days
        self.use_llm = use_llm
        self.rewriter = None

        # LLM mode is opt-in. When on, an LLM claim extractor (with the rule
        # extractor as a fallback) replaces the default, and an LLM rewriter
        # upgrades the remediation suggestions. Both no-op safely if no client
        # or key is available, so the deterministic path is never broken.
        if use_llm and extractor is None:
            from .claims.extract import LLMClaimExtractor, RuleClaimExtractor
            from .integrations.llm_client import get_client
            client = llm_client or get_client()
            if client is not None:
                extractor = LLMClaimExtractor(client=client,
                                              fallback=RuleClaimExtractor())
                from .integrations.llm_rewrite import AnthropicRewriter
                self.rewriter = AnthropicRewriter(client=client)

        self.staleness = StalenessAgent()
        self.drift = DriftAgent(extractor=extractor)
        self.expertise = ExpertiseAgent()
        self.remediation = RemediationAgent()

    def run(self, repo_path: str, plan_limit: int = 25) -> AnalysisResult:
        timings: dict[str, float] = {}

        t = time.perf_counter()
        snap = load_repo(repo_path, inactivity_days=self.inactivity_days)
        timings["load"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        entities, gt = ingest_code(snap)
        docs = ingest_docs(snap)
        timings["parse"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        kg = build_graph(snap, entities, docs, gt)
        timings["graph"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        raw: list[Finding] = []
        raw += self.staleness.run(kg, gt)
        timings["staleness"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        raw += self.drift.run(kg, gt)
        timings["drift"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        raw += self.expertise.run(kg, snap)
        timings["expertise"] = round(time.perf_counter() - t, 3)

        t = time.perf_counter()
        score_findings(raw, kg, self.scoring)
        surfaced = filter_relevant(raw, self.scoring)
        plan = self.remediation.plan(
            surfaced, kg, snap, gt,
            claim_results=self.drift.last_results,
            limit=plan_limit,
        )
        actions = plan.actions
        timings["fusion"] = round(time.perf_counter() - t, 3)

        # LLM mode: turn worded suggestions into concrete proposed edits.
        llm_enriched = 0
        if self.rewriter is not None:
            from .integrations.llm_rewrite import enrich
            try:
                llm_enriched = enrich(plan.fixes, self.rewriter)
            except Exception:
                llm_enriched = 0
        timings["total"] = round(sum(timings.values()), 3)

        loc = sum(snap.read(f).count("\n") for f in snap.code_files)
        metrics: dict[str, Any] = {
            "files": {
                "code": len(snap.code_files),
                "docs": len(snap.doc_files),
                "config": len(snap.config_files),
                "loc": loc,
            },
            "graph": kg.summary(),
            "doc_linking": {
                "coverage": round(kg.link_stats.coverage, 4),
                "by_path": kg.link_stats.by_path,
                "by_symbol": kg.link_stats.by_symbol,
                "by_module": kg.link_stats.by_module,
                "by_lexical": kg.link_stats.by_lexical,
            },
            "drift": self.drift.metrics(),
            "expertise": self.expertise.metrics(),
            "remediation": plan.metrics,
            "llm": {"enabled": self.rewriter is not None,
                    "extractor": self.drift.extractor.name,
                    "suggestions_rewritten": llm_enriched},
            "review_queue": len(self.drift.review_queue()),
            "ground_truth": {
                "dependencies": len(gt.dependencies),
                "env_keys": len(gt.env_keys),
                "symbols": len(gt.symbols),
                "modules": len(gt.modules),
                "commands": len(gt.commands),
            },
        }
        if loc:
            metrics["throughput_min_per_10k_loc"] = round(
                timings["total"] / 60 * 10000 / loc, 4
            )

        return AnalysisResult(
            repo=str(snap.root),
            head=snap.head,
            graph=kg,
            snapshot=snap,
            ground_truth=gt,
            findings_all=raw,
            findings=surfaced,
            actions=actions,
            fixes=plan.fixes,
            tickets=plan.tickets,
            patch=plan.patch,
            metrics=metrics,
            timings=timings,
        )


def analyse(repo_path: str, **kwargs) -> AnalysisResult:
    return Pipeline(**kwargs).run(repo_path)
