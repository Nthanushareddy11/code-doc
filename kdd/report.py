"""Report rendering."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from .pipeline import AnalysisResult

_SIGNAL_LABEL = {
    "claim_violation": "Claim violation",
    "reference_rot": "Reference rot",
    "contradiction": "Contradiction",
    "freshness": "Freshness lag",
    "expertise_risk": "Expertise risk",
}


def to_json(result: AnalysisResult, indent: int = 2) -> str:
    return json.dumps(result.to_dict(), indent=indent, default=str)


def to_markdown(result: AnalysisResult, top: int = 20) -> str:
    m = result.metrics
    g = m["graph"]
    lines: list[str] = []
    a = lines.append

    a("# Knowledge Decay Report")
    a("")
    a(f"Repository: `{result.repo}`  ")
    a(f"Commit: `{result.head[:12]}`  ")
    a(f"Generated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
    a("")

    a("## Corpus")
    a("")
    a("| Quantity | Value |")
    a("| --- | ---: |")
    a(f"| Code files | {m['files']['code']} |")
    a(f"| Documentation files | {m['files']['docs']} |")
    a(f"| Configuration files | {m['files']['config']} |")
    a(f"| Lines of code | {m['files']['loc']:,} |")
    a(f"| Code entities | {g['code_entities']} |")
    a(f"| Documentation units | {g['doc_units']} |")
    a(f"| Contributors | {g['contributors']} |")
    a(f"| Graph nodes / edges | {g['nodes']} / {g['edges']} |")
    a(f"| Doc-to-code link coverage | {m['doc_linking']['coverage']:.1%} |")
    a("")

    a("## Detection summary")
    a("")
    a("| Signal | Raw | Surfaced |")
    a("| --- | ---: | ---: |")
    raw_counts = result.by_signal()
    surf_counts = result.by_signal(result.findings)
    for sig in sorted(set(raw_counts) | set(surf_counts)):
        a(f"| {_SIGNAL_LABEL.get(sig, sig)} | {raw_counts.get(sig, 0)} | {surf_counts.get(sig, 0)} |")
    a(f"| **Total** | **{len(result.findings_all)}** | **{len(result.findings)}** |")
    a("")
    a(f"Relevance filtering suppressed {result.suppression_rate:.1%} of raw findings.")
    a("")

    d = m["drift"]
    a("## Claim verification")
    a("")
    a("| Metric | Value |")
    a("| --- | ---: |")
    a(f"| Sentences scanned | {d.get('sentences_scanned', 0)} |")
    a(f"| Sentences yielding a typed claim | {d.get('typed_sentences', 0)} ({d.get('typed_sentence_rate', 0):.1%}) |")
    a(f"| Claims extracted | {d.get('claims', 0)} |")
    a(f"| Supported | {d.get('supported', 0)} |")
    a(f"| Violated | {d.get('violated', 0)} |")
    a(f"| Unresolved (review queue) | {d.get('unresolved', 0)} |")
    a(f"| Resolution rate | {d.get('resolution_rate', 0):.1%} |")
    a(f"| Violation rate among resolved | {d.get('violation_rate', 0):.1%} |")
    a("")

    if d.get("by_type"):
        a("Verdicts by claim type:")
        a("")
        a("| Claim type | Supported | Violated | Unresolved |")
        a("| --- | ---: | ---: | ---: |")
        for ctype, counts in d["by_type"].items():
            a(f"| {ctype} | {counts.get('supported', 0)} | "
              f"{counts.get('violated', 0)} | {counts.get('unresolved', 0)} |")
        a("")

    e = m["expertise"]
    if e.get("files_scored"):
        a("## Expertise risk")
        a("")
        a("| Metric | Value |")
        a("| --- | ---: |")
        a(f"| Files scored | {e['files_scored']} |")
        a(f"| Mean active bus factor | {e['mean_active_bus_factor']} |")
        a(f"| Files at risk | {e['files_at_risk']} ({e['at_risk_rate']:.1%}) |")
        a(f"| Files with no active contributor | {e['orphaned_files']} |")
        a("")

    a(f"## Ranked remediation plan (top {min(top, len(result.actions))})")
    a("")
    if not result.actions:
        a("No findings above the relevance threshold.")
    else:
        a("| # | Score | Target | Action | Owner | Effort |")
        a("| ---: | ---: | --- | --- | --- | --- |")
        for act in result.actions[:top]:
            owner = act.suggested_owner or "unassigned"
            a(f"| {act.rank} | {act.score:.3f} | `{act.target}` | {act.action} "
              f"| {owner} | {act.effort} |")
    a("")

    rem = m.get("remediation", {})
    if rem:
        a("## Remediation output")
        a("")
        a("| Metric | Value |")
        a("| --- | ---: |")
        a(f"| Ranked actions | {rem.get('actions', 0)} |")
        a(f"| Tickets generated | {rem.get('tickets', 0)} |")
        a(f"| Fixes drafted | {rem.get('fixes_drafted', 0)} |")
        a(f"| — applyable patches | {rem.get('auto_patches', 0)} |")
        a(f"| — review suggestions | {rem.get('suggestions', 0)} |")
        a(f"| Auto-fixable rate | {rem.get('auto_fixable_rate', 0):.1%} |")
        a("")

    patches = [x for x in result.fixes if x.is_patch]
    if patches:
        a("## Drafted fixes (applyable)")
        a("")
        a("Each patch below is generated from ground truth and validated with "
          "`git apply`. The combined diff is written to the patch file when "
          "`--patch` is passed.")
        a("")
        for x in patches[:top]:
            a(f"**{x.path}** — {x.explanation} _(confidence {x.confidence:.0%})_")
            a("")
            a("```diff")
            a(x.diff.rstrip("\n"))
            a("```")
            a("")

    if result.tickets:
        a("## Generated tickets")
        a("")
        a("| ID | Priority | Title | Owner | Effort | Patch |")
        a("| --- | ---: | --- | --- | --- | :---: |")
        for t in result.tickets[:top]:
            owner = t.suggested_owner or "unassigned"
            a(f"| {t.id} | {t.priority} | {t.title} | {owner} | {t.effort} "
              f"| {'yes' if t.has_patch else '—'} |")
        a("")
        a("Full ticket bodies (Markdown, ready to paste into a tracker) are "
          "written to the tickets directory when `--tickets` is passed.")
        a("")

    a("## Top findings in detail")
    a("")
    for f in result.findings[:top]:
        a(f"### {f.score:.3f} — {_SIGNAL_LABEL.get(f.signal.value, f.signal.value)}")
        a("")
        a(f"{f.description}")
        a("")
        a(f"- Subject: `{f.subject_id}`")
        a(f"- Severity {f.severity:.2f} × confidence {f.confidence:.2f} × "
          f"criticality {f.criticality:.2f}")
        if f.evidence:
            a(f"- Evidence: {f.evidence}")
        a("")

    a("## Timings")
    a("")
    a("| Stage | Seconds |")
    a("| --- | ---: |")
    for k, v in result.timings.items():
        a(f"| {k} | {v} |")
    if "throughput_min_per_10k_loc" in m:
        a("")
        a(f"Throughput: {m['throughput_min_per_10k_loc']} minutes per 10k LOC.")
    a("")
    return "\n".join(lines)
