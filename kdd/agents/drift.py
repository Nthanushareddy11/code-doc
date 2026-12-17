"""Code Drift Agent.

Extracts typed factual claims from documentation prose and verifies each one
against the repository's ground truth. Violated claims become findings;
unresolved claims are counted and routed to the review queue rather than
scored, which is what keeps precision from collapsing on prose-heavy docs.
"""

from __future__ import annotations

from ..claims.extract import ExtractionReport, RuleClaimExtractor, extract_all
from ..claims.verify import verification_summary, verify_all
from ..ingest.code_parser import GroundTruth
from ..ingest.graph import KnowledgeGraph
from ..models import ClaimResult, ClaimType, Finding, Signal, Verdict

# Confidence per claim type, reflecting how reliable the ground truth is.
_TYPE_CONFIDENCE = {
    ClaimType.FILE_PATH: 0.95,
    ClaimType.CONFIG_KEY: 0.80,
    ClaimType.DEPENDENCY: 0.75,
    ClaimType.SYMBOL: 0.65,
    ClaimType.COMMAND: 0.70,
}

_TYPE_SEVERITY = {
    ClaimType.DEPENDENCY: 0.85,
    ClaimType.FILE_PATH: 0.70,
    ClaimType.CONFIG_KEY: 0.75,
    ClaimType.SYMBOL: 0.60,
    ClaimType.COMMAND: 0.55,
}


class DriftAgent:
    name = "code_drift"

    def __init__(self, extractor=None) -> None:
        self.extractor = extractor or RuleClaimExtractor()
        self.last_extraction: ExtractionReport | None = None
        self.last_results: list[ClaimResult] = []

    def run(self, kg: KnowledgeGraph, gt: GroundTruth) -> list[Finding]:
        docs = list(kg.docs.values())
        claims, report = extract_all(docs, self.extractor)
        doc_paths = {d.id: d.path for d in docs}
        results = verify_all(claims, gt, doc_paths)
        self.last_extraction = report
        self.last_results = results

        findings: list[Finding] = []
        for r in results:
            if r.verdict is not Verdict.VIOLATED:
                continue
            c = r.claim
            doc = kg.docs.get(c.doc_id)
            heading = doc.heading if doc else c.doc_id
            path = doc.path if doc else ""
            findings.append(
                Finding(
                    id=f"drift:{c.id}",
                    signal=Signal.CLAIM_VIOLATION,
                    subject_id=c.doc_id,
                    description=(
                        f"'{heading}' in {path} makes a {c.claim_type.value} claim "
                        f"about '{c.subject}' that the code contradicts"
                    ),
                    severity=_TYPE_SEVERITY.get(c.claim_type, 0.6),
                    confidence=_TYPE_CONFIDENCE.get(c.claim_type, 0.6),
                    evidence=r.evidence,
                )
            )
        return findings

    def review_queue(self) -> list[ClaimResult]:
        """Unresolved claims a human must judge; never scored automatically."""
        return [r for r in self.last_results if r.verdict is Verdict.UNRESOLVED]

    def metrics(self) -> dict[str, object]:
        m: dict[str, object] = dict(verification_summary(self.last_results))
        if self.last_extraction:
            m["sentences_scanned"] = self.last_extraction.sentences
            m["typed_sentences"] = self.last_extraction.typed
            m["narrative_sentences"] = self.last_extraction.narrative
            m["typed_sentence_rate"] = round(self.last_extraction.typed_rate, 4)
            m["claims_by_type"] = self.last_extraction.by_type
        m["extractor"] = self.extractor.name
        return m
