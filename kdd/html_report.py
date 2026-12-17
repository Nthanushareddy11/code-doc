"""Self-contained HTML report.

Produces a single file with no external assets, no CDN and no network calls, so
it opens from disk and can be attached to an email or a submission. The bar
charts are plain divs rather than a charting library, which keeps the output
dependency-free and printable.
"""

from __future__ import annotations

import html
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

_EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2}

_CSS = """
*,*::before,*::after{box-sizing:border-box}
:root{
  --ink:#16243b; --ink2:#2e4a6b; --muted:#5a6b7d; --line:#dde3ea;
  --bg:#f6f8fa; --card:#fff; --accent:#1f3864;
  --sig-claim_violation:#8e2626; --sig-reference_rot:#b8541a;
  --sig-contradiction:#7a5c00; --sig-freshness:#2e4a6b;
  --sig-expertise_risk:#0e6e64;
}
body{margin:0;background:var(--bg);color:var(--ink);
  font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:1160px;margin:0 auto;padding:32px 24px 64px}
header{border-bottom:2px solid var(--accent);padding-bottom:18px;margin-bottom:28px}
h1{margin:0 0 6px;font-size:26px;color:var(--accent);letter-spacing:-.2px}
.sub{color:var(--muted);font-size:13px}
.sub code{background:#e9edf2;padding:1px 5px;border-radius:3px;font-size:12px}
h2{font-size:17px;margin:34px 0 12px;color:var(--accent)}
/* Flexbox rather than grid: the report must render identically in older
   engines and in print-to-PDF, where grid support is unreliable. */
.cards{display:flex;flex-wrap:wrap;margin:0 -6px}
.card{flex:1 1 150px;min-width:150px;margin:6px;background:var(--card);
  border:1px solid var(--line);border-radius:6px;padding:14px 16px}
.card .n{font-size:26px;font-weight:700;color:var(--accent);line-height:1.1}
.card .l{font-size:11px;color:var(--muted);text-transform:uppercase;
  letter-spacing:.6px;margin-top:4px}
table{width:100%;border-collapse:collapse;background:var(--card);
  border:1px solid var(--line);border-radius:6px;overflow:hidden;font-size:13.5px}
th{background:var(--accent);color:#fff;text-align:left;padding:9px 12px;
  font-weight:600;font-size:12.5px}
td{padding:9px 12px;border-top:1px solid var(--line);vertical-align:top}
tbody tr:nth-child(even){background:#fafbfc}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
code,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px}
.tag{display:inline-block;padding:2px 8px;border-radius:10px;color:#fff;
  font-size:11px;font-weight:600;white-space:nowrap}
.bar{height:9px;background:#e9edf2;border-radius:5px;overflow:hidden;min-width:70px}
.bar>span{display:block;height:100%}
.eff{font-size:11px;padding:2px 7px;border-radius:3px;border:1px solid var(--line);
  color:var(--muted);white-space:nowrap}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;
  padding:10px 14px;margin-bottom:8px}
summary{cursor:pointer;font-weight:600;font-size:14px;outline:none}
details p{margin:8px 0 0;color:var(--muted);font-size:13px}
.ev{background:#f6f8fa;border-left:3px solid var(--line);padding:7px 10px;
  margin-top:8px;font-size:12.5px;color:var(--ink2)}
.note{color:var(--muted);font-size:12.5px;margin-top:8px}
footer{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);
  color:var(--muted);font-size:12px}
.diff{background:#0f1b2d;border-radius:6px;padding:10px 12px;margin:6px 0 4px;
  overflow-x:auto;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;
  line-height:1.5;color:#c7d2e0}
.diff .h{color:#7f96b3}.diff .add{color:#7ee0a8}.diff .del{color:#f19a9a}
.fix{background:var(--card);border:1px solid var(--line);border-radius:6px;
  padding:12px 14px;margin-bottom:10px}
.fix .why{color:var(--muted);font-size:12.5px;margin-top:4px}
.pill{display:inline-block;font-size:10.5px;font-weight:700;padding:1px 7px;
  border-radius:9px;background:#0e6e64;color:#fff;vertical-align:middle}
@media print{body{background:#fff}.wrap{max-width:none}details{break-inside:avoid}
  .diff{background:#f2f5f8;color:#16243b}.diff .add{color:#137a45}.diff .del{color:#a11}}
"""


def _diff_html(diff: str) -> str:
    out = []
    for line in diff.splitlines():
        if line.startswith(("---", "+++", "@@")):
            cls = "h"
        elif line.startswith("+"):
            cls = "add"
        elif line.startswith("-"):
            cls = "del"
        else:
            cls = ""
        out.append(f"<span class='{cls}'>{html.escape(line)}</span>")
    return "<div class='diff'>" + "<br>".join(out) + "</div>"


def _e(x: object) -> str:
    return html.escape(str(x), quote=True)


def _pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def _card(value: str, label: str) -> str:
    return f'<div class="card"><div class="n">{_e(value)}</div><div class="l">{_e(label)}</div></div>'


def _tag(signal: str) -> str:
    label = _SIGNAL_LABEL.get(signal, signal)
    return f'<span class="tag" style="background:var(--sig-{_e(signal)})">{_e(label)}</span>'


def to_html(result: AnalysisResult, top: int = 25) -> str:
    m = result.metrics
    g = m["graph"]
    d = m["drift"]
    exp = m["expertise"]

    raw = result.by_signal()
    surfaced = result.by_signal(result.findings)
    max_raw = max(raw.values(), default=1)

    p: list[str] = []
    a = p.append

    a("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>")
    a("<meta name='viewport' content='width=device-width,initial-scale=1'>")
    a(f"<title>Knowledge Decay Report — {_e(result.repo)}</title>")
    a(f"<style>{_CSS}</style></head><body><div class='wrap'>")

    a("<header><h1>Knowledge Decay Report</h1><div class='sub'>")
    a(f"Repository <code>{_e(result.repo)}</code> &nbsp;·&nbsp; ")
    a(f"commit <code>{_e(result.head[:12])}</code> &nbsp;·&nbsp; ")
    a(f"generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
    a("</div></header>")

    # -- headline numbers
    a("<div class='cards'>")
    a(_card(f"{m['files']['loc']:,}", "lines of code"))
    a(_card(str(g["code_entities"]), "code entities"))
    a(_card(str(g["doc_units"]), "doc units"))
    a(_card(str(g["contributors"]), "contributors"))
    a(_card(_pct(m["doc_linking"]["coverage"]), "doc→code coverage"))
    a(_card(str(len(result.findings_all)), "raw findings"))
    a(_card(str(len(result.findings)), "surfaced"))
    a(_card(_pct(result.suppression_rate), "suppressed"))
    a("</div>")

    # -- detection summary with inline bars
    a("<h2>Detection summary</h2><table><thead><tr>")
    a("<th>Signal</th><th class='num'>Raw</th><th class='num'>Surfaced</th>"
      "<th style='width:34%'>Share of raw findings</th></tr></thead><tbody>")
    for sig in sorted(set(raw) | set(surfaced), key=lambda s: -raw.get(s, 0)):
        n = raw.get(sig, 0)
        width = 100 * n / max_raw if max_raw else 0
        a(f"<tr><td>{_tag(sig)}</td><td class='num'>{n}</td>"
          f"<td class='num'>{surfaced.get(sig, 0)}</td>"
          f"<td><div class='bar'><span style='width:{width:.1f}%;"
          f"background:var(--sig-{_e(sig)})'></span></div></td></tr>")
    a(f"<tr><td><strong>Total</strong></td><td class='num'><strong>"
      f"{len(result.findings_all)}</strong></td><td class='num'><strong>"
      f"{len(result.findings)}</strong></td><td></td></tr>")
    a("</tbody></table>")
    a(f"<p class='note'>Relevance filtering suppressed {_pct(result.suppression_rate)} "
      f"of raw findings. Detection is rarely the binding constraint; relevance is.</p>")

    # -- claim verification
    a("<h2>Claim verification</h2><div class='cards'>")
    a(_card(str(d.get("claims", 0)), "claims extracted"))
    a(_card(str(d.get("supported", 0)), "supported"))
    a(_card(str(d.get("violated", 0)), "violated"))
    a(_card(str(d.get("unresolved", 0)), "review queue"))
    a(_card(_pct(d.get("resolution_rate", 0)), "resolution rate"))
    a(_card(_pct(d.get("violation_rate", 0)), "violation rate"))
    a("</div>")

    if d.get("by_type"):
        a("<table style='margin-top:12px'><thead><tr><th>Claim type</th>"
          "<th class='num'>Supported</th><th class='num'>Violated</th>"
          "<th class='num'>Unresolved</th></tr></thead><tbody>")
        for ctype, counts in d["by_type"].items():
            a(f"<tr><td class='mono'>{_e(ctype)}</td>"
              f"<td class='num'>{counts.get('supported', 0)}</td>"
              f"<td class='num'>{counts.get('violated', 0)}</td>"
              f"<td class='num'>{counts.get('unresolved', 0)}</td></tr>")
        a("</tbody></table>")
        a("<p class='note'>Unresolved claims are routed for human review rather "
          "than scored. Absence of ground truth is not treated as evidence of drift.</p>")

    # -- expertise
    if exp.get("files_scored"):
        a("<h2>Expertise risk</h2><div class='cards'>")
        a(_card(str(exp["files_scored"]), "files scored"))
        a(_card(str(exp["mean_active_bus_factor"]), "mean active bus factor"))
        a(_card(str(exp.get("mean_active_authors", "—")), "mean active authors"))
        a(_card(f"{exp['files_at_risk']} ({_pct(exp['at_risk_rate'])})", "files at risk"))
        a(_card(str(exp["orphaned_files"]), "no active contributor"))
        a("</div>")

    # -- remediation plan
    a(f"<h2>Ranked remediation plan</h2>")
    if not result.actions:
        a("<p class='note'>No findings above the relevance threshold.</p>")
    else:
        a("<table><thead><tr><th class='num'>#</th><th class='num'>Score</th>"
          "<th>Target</th><th>Action</th><th>Owner</th><th>Effort</th>"
          "<th>Ticket</th><th>Patch</th>"
          "</tr></thead><tbody>")
        for act in result.actions[:top]:
            patch_cell = "<span class='pill'>ready</span>" if act.has_fix else "—"
            a(f"<tr><td class='num'>{act.rank}</td>"
              f"<td class='num'>{act.score:.3f}</td>"
              f"<td class='mono'>{_e(act.target)}</td>"
              f"<td>{_e(act.action)}</td>"
              f"<td>{_e(act.suggested_owner or 'unassigned')}</td>"
              f"<td><span class='eff'>{_e(act.effort)}</span></td>"
              f"<td class='mono'>{_e(act.ticket_id or '')}</td>"
              f"<td>{patch_cell}</td></tr>")
        a("</tbody></table>")

    # -- remediation output (Phase 5)
    rem = m.get("remediation", {})
    if rem:
        a("<h2>Remediation output</h2><div class='cards'>")
        a(_card(str(rem.get("tickets", 0)), "tickets generated"))
        a(_card(str(rem.get("fixes_drafted", 0)), "fixes drafted"))
        a(_card(str(rem.get("auto_patches", 0)), "applyable patches"))
        a(_card(str(rem.get("suggestions", 0)), "review suggestions"))
        a(_card(_pct(rem.get("auto_fixable_rate", 0)), "auto-fixable rate"))
        a("</div>")

    patches = [x for x in result.fixes if x.is_patch]
    if patches:
        a("<h2>Drafted fixes</h2>")
        a("<p class='note'>Generated from ground truth and validated with "
          "<code>git apply</code>. Suggestions that need a maintainer's judgement "
          "are carried in their tickets rather than auto-patched.</p>")
        for x in patches[:top]:
            a("<div class='fix'>")
            a(f"<div class='mono'>{_e(x.path)} — line {x.line}</div>")
            a(_diff_html(x.diff))
            a(f"<div class='why'>{_e(x.explanation)} "
              f"(confidence {x.confidence:.0%})</div>")
            a("</div>")

    if result.tickets:
        a("<h2>Generated tickets</h2>")
        a("<table><thead><tr><th>ID</th><th class='num'>Priority</th>"
          "<th>Title</th><th>Owner</th><th>Effort</th><th>Patch</th>"
          "</tr></thead><tbody>")
        for t in result.tickets[:top]:
            a(f"<tr><td class='mono'>{_e(t.id)}</td>"
              f"<td class='num'>{t.priority}</td>"
              f"<td>{_e(t.title)}</td>"
              f"<td>{_e(t.suggested_owner or 'unassigned')}</td>"
              f"<td><span class='eff'>{_e(t.effort)}</span></td>"
              f"<td>{'yes' if t.has_patch else '—'}</td></tr>")
        a("</tbody></table>")

    # -- findings detail
    a("<h2>Findings in detail</h2>")
    for f in result.findings[:top]:
        a("<details><summary>"
          f"{_tag(f.signal.value)} &nbsp; <span class='mono'>{f.score:.3f}</span> &nbsp; "
          f"{_e(f.description)}</summary>")
        a(f"<p>Subject <code>{_e(f.subject_id)}</code><br>"
          f"severity {f.severity:.2f} × confidence {f.confidence:.2f} × "
          f"criticality {f.criticality:.2f} = <strong>{f.score:.3f}</strong></p>")
        if f.evidence:
            a(f"<div class='ev'>{_e(f.evidence)}</div>")
        a("</details>")

    # -- timings
    a("<h2>Performance</h2><table><thead><tr><th>Stage</th>"
      "<th class='num'>Seconds</th></tr></thead><tbody>")
    for k, v in result.timings.items():
        a(f"<tr><td>{_e(k)}</td><td class='num'>{v}</td></tr>")
    a("</tbody></table>")
    if "throughput_min_per_10k_loc" in m:
        a(f"<p class='note'>Throughput: {m['throughput_min_per_10k_loc']} "
          f"minutes per 10,000 lines of code.</p>")

    a("<footer>Cross-Team Knowledge Decay Detector · "
      "generated offline, no external assets</footer>")
    a("</div></body></html>")
    return "\n".join(p)
