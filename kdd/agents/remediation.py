"""Remediation Agent — Phase 5.

The scoring module already fuses and ranks findings into owner-assigned actions.
This agent completes the phase: for every ranked action it drafts a concrete
edit and writes a tracker-ready ticket.

Two classes of drafted fix, kept deliberately separate:

  PATCH       the correct value is recoverable from ground truth, so the edit
              is mechanical. A dependency documented at the wrong major version,
              a link to a file that has demonstrably moved, a documented path
              with a unique new location — these produce a real unified diff
              that `git apply` accepts.

  SUGGESTION  the finding is real but the correct replacement is a judgement
              call (a symbol that was renamed to something unknown, a config
              key that may need adding *or* removing). These produce a worded
              recommendation and a ticket, never a silent auto-edit.

This split is the honest position: the agent automates what is deterministic
and routes the rest to a human, rather than fabricating confident fixes.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field

from ..ingest.code_parser import GroundTruth
from ..ingest.graph import KnowledgeGraph
from ..models import (
    ClaimResult,
    DraftedFix,
    Finding,
    FixKind,
    RemediationAction,
    Signal,
    Ticket,
)
from ..scoring import plan_remediation

# manifest pins flask==2.2.5   /   the file appears to have moved to src/x.py
_PIN = re.compile(r"manifest pins\s+[A-Za-z0-9._-]+\s*([<>=!~]{1,2}\s*[0-9][0-9A-Za-z.*+!-]*)")
_MOVED = re.compile(r"moved to\s+([^\s]+)")
_WHY = {
    Signal.CLAIM_VIOLATION: "A reader following this documentation will act on a fact the code no longer supports.",
    Signal.REFERENCE_ROT: "A link here leads nowhere, so the referenced material cannot be found.",
    Signal.CONTRADICTION: "Two sections state different values; a reader cannot tell which is current.",
    Signal.FRESHNESS: "The code this section describes has changed since the section was last touched.",
    Signal.EXPERTISE_RISK: "Knowledge of this file is concentrated in contributors who are no longer active.",
}


@dataclass
class RemediationPlan:
    actions: list[RemediationAction]
    fixes: list[DraftedFix] = field(default_factory=list)
    tickets: list[Ticket] = field(default_factory=list)
    patch: str = ""                      # combined, applyable diff of every PATCH fix
    metrics: dict[str, object] = field(default_factory=dict)


class RemediationAgent:
    name = "remediation"

    def plan(
        self,
        findings: list[Finding],
        kg: KnowledgeGraph,
        snap,
        gt: GroundTruth,
        claim_results: list[ClaimResult] | None = None,
        limit: int = 25,
    ) -> RemediationPlan:
        actions = plan_remediation(findings, kg, snap, limit=limit)
        finding_by_id = {f.id: f for f in findings}
        result_by_finding = {
            f"drift:{r.claim.id}": r for r in (claim_results or [])
        }

        fixes: list[DraftedFix] = []
        tickets: list[Ticket] = []
        file_edits: dict[str, list[tuple[int, str, str]]] = {}   # path -> (line_idx, old, new)

        for act in actions:
            f = finding_by_id.get(act.finding_id)
            if f is None:
                continue

            fix = self._draft_fix(f, kg, snap, gt, result_by_finding.get(f.id))
            if fix is not None:
                fixes.append(fix)
                act.has_fix = fix.is_patch
                if fix.is_patch:
                    file_edits.setdefault(fix.path, []).append(
                        (fix.line - 1, fix.before, fix.after)
                    )

            ticket = self._write_ticket(act, f, fix)
            act.ticket_id = ticket.id
            tickets.append(ticket)

        combined = self._combine_patch(file_edits, snap)

        n_patch = sum(1 for x in fixes if x.is_patch)
        metrics = {
            "actions": len(actions),
            "fixes_drafted": len(fixes),
            "auto_patches": n_patch,
            "suggestions": len(fixes) - n_patch,
            "tickets": len(tickets),
            "auto_fixable_rate": round(n_patch / len(actions), 4) if actions else 0.0,
        }
        return RemediationPlan(
            actions=actions, fixes=fixes, tickets=tickets,
            patch=combined, metrics=metrics,
        )

    # -- fix drafting ------------------------------------------------------

    def _draft_fix(self, f, kg, snap, gt, result) -> DraftedFix | None:
        if f.signal is Signal.CLAIM_VIOLATION and result is not None:
            return self._fix_claim(f, kg, snap, gt, result)
        if f.signal is Signal.REFERENCE_ROT:
            return self._fix_reference_rot(f, kg, snap, gt)
        if f.signal is Signal.CONTRADICTION:
            return self._suggest_contradiction(f, kg)
        # freshness and expertise risk have no single-line textual fix; the
        # ticket carries the instruction instead.
        return None

    def _locate(self, snap, path: str, needle: str, lo: int, hi: int) -> tuple[int, str] | None:
        """Find the 1-based file line inside [lo, hi] that contains needle."""
        lines = snap.read(path).splitlines()
        lo = max(1, lo)
        hi = min(len(lines), hi) if hi else len(lines)
        for i in range(lo, hi + 1):
            if needle and needle in lines[i - 1]:
                return i, lines[i - 1]
        # fall back to a whole-file scan; docs are small
        for i, line in enumerate(lines, start=1):
            if needle and needle in line:
                return i, line
        return None

    def _fix_claim(self, f, kg, snap, gt, result) -> DraftedFix | None:
        claim = result.claim
        doc = kg.docs.get(f.subject_id)
        if doc is None:
            return None
        path = doc.path
        ctype = claim.claim_type.value

        # 1. dependency documented at the wrong version -> replace the number
        if ctype == "dependency":
            pin = _PIN.search(result.evidence)
            doc_ver = _num(claim.detail)
            if pin and doc_ver:
                correct = pin.group(1).replace(" ", "")
                correct_num = _num(correct)
                loc = self._locate(snap, path, doc_ver, doc.line_start, doc.line_end)
                if loc and correct_num:
                    line_no, old = loc
                    new = old.replace(doc_ver, correct_num, 1)
                    if new != old:
                        return self._patch(
                            f.id, path, line_no, old, new, 0.85,
                            f"Manifest pins {claim.subject}{correct}; documentation "
                            f"stated {doc_ver}.",
                        )
            return self._suggestion(
                f.id, path,
                f"Update the {claim.subject} version in this section to match the "
                f"project manifest, or remove the requirement if it no longer applies.",
                0.4,
            )

        # 2. documented path that has moved to a unique new location
        if ctype == "file_path":
            moved = _MOVED.search(result.evidence)
            loc = self._locate(snap, path, claim.subject, doc.line_start, doc.line_end)
            if moved and loc:
                line_no, old = loc
                new = old.replace(claim.subject, moved.group(1), 1)
                if new != old:
                    return self._patch(
                        f.id, path, line_no, old, new, 0.9,
                        f"'{claim.subject}' no longer exists; the file is now at "
                        f"{moved.group(1)}.",
                    )
            return self._suggestion(
                f.id, path,
                f"'{claim.subject}' does not exist in the current tree. Point this "
                f"reference at the current path or delete it.",
                0.45,
            )

        # 3. symbol / config key / command: correct value needs a human
        target = claim.subject
        verb = {
            "symbol": f"`{target}()` is called here but defined nowhere in the code. "
                      f"Update the name to the current symbol or remove the call.",
            "config_key": f"`{target}` is documented but read nowhere and declared in "
                          f"no config file. Add it to configuration or drop it from the docs.",
            "command": f"`make {target}` has no matching Makefile target. Add the target "
                       f"or correct the documented command.",
        }.get(ctype, f"Correct the '{target}' statement to match the code.")
        return self._suggestion(f.id, path, verb, 0.4)

    def _fix_reference_rot(self, f, kg, snap, gt) -> DraftedFix | None:
        doc = kg.docs.get(f.subject_id)
        if doc is None:
            return None
        path = doc.path
        broken = [b.strip() for b in f.evidence.replace("broken targets:", "").split(",") if b.strip()]
        for target in broken:
            tail = target.split("/")[-1]
            moved = sorted(x for x in gt.files if x.endswith("/" + tail) or x == tail)
            loc = self._locate(snap, path, target, doc.line_start, doc.line_end)
            if not loc:
                continue
            line_no, old = loc
            if moved:
                new = old.replace(target, moved[0], 1)
                if new != old:
                    return self._patch(
                        f.id, path, line_no, old, new, 0.9,
                        f"Link target '{target}' moved to {moved[0]}.",
                    )
            return self._suggestion(
                f.id, path,
                f"The link to '{target}' is broken and the file is not present "
                f"elsewhere. Remove the link or repoint it.",
                0.6,
            )
        return None

    def _suggest_contradiction(self, f, kg) -> DraftedFix | None:
        doc = kg.docs.get(f.subject_id)
        path = doc.path if doc else f.subject_id.split("#")[0]
        return self._suggestion(
            f.id, path,
            f"{f.description}. {f.evidence}. Decide the current value against the "
            f"code and state it once, then reference it from the other section.",
            0.45,
        )

    # -- builders ----------------------------------------------------------

    def _patch(self, fid, path, line_no, old, new, conf, why) -> DraftedFix:
        diff = self._unified(path, {line_no - 1: (old, new)}, self._safe_lines(old))
        return DraftedFix(
            finding_id=fid, path=path, kind=FixKind.PATCH, line=line_no,
            before=old, after=new, diff=diff, confidence=conf, explanation=why,
        )

    def _suggestion(self, fid, path, text, conf) -> DraftedFix:
        return DraftedFix(
            finding_id=fid, path=path, kind=FixKind.SUGGESTION, line=0,
            before="", after="", diff="", confidence=conf, explanation=text,
        )

    @staticmethod
    def _safe_lines(_old):
        return None

    def _unified(self, path, edits: dict[int, tuple[str, str]], _all=None) -> str:
        """One-line unified diff for display (self-contained hunk)."""
        line_idx = next(iter(edits))
        old, new = edits[line_idx]
        a = [old + "\n"]
        b = [new + "\n"]
        hunk = (
            f"--- a/{path}\n+++ b/{path}\n"
            f"@@ -{line_idx + 1},1 +{line_idx + 1},1 @@\n"
            f"-{old}\n+{new}\n"
        )
        return hunk

    def _combine_patch(self, file_edits, snap) -> str:
        """A single diff over whole files that `git apply` accepts."""
        chunks: list[str] = []
        for path, edits in sorted(file_edits.items()):
            original = snap.read(path).splitlines(keepends=False)
            patched = list(original)
            for line_idx, old, new in edits:
                if 0 <= line_idx < len(patched) and patched[line_idx] == old:
                    patched[line_idx] = new
            diff = difflib.unified_diff(
                [l + "\n" for l in original],
                [l + "\n" for l in patched],
                fromfile=f"a/{path}", tofile=f"b/{path}", n=2,
            )
            text = "".join(diff)
            if text:
                chunks.append(text)
        return "\n".join(chunks)

    # -- tickets -----------------------------------------------------------

    def _write_ticket(self, act: RemediationAction, f: Finding, fix: DraftedFix | None) -> Ticket:
        ticket_id = f"KDD-{act.rank:03d}"
        signal = f.signal.value
        title = f"[{signal}] {_short(f.description, 80)}"

        labels = ["knowledge-decay", signal, f"effort:{act.effort}"]
        if fix and fix.is_patch:
            labels.append("auto-fixable")
        elif fix:
            labels.append("needs-review")

        body: list[str] = []
        body.append(f"**Priority {act.rank}** · score {act.score:.3f} · "
                    f"criticality {f.criticality:.2f}")
        body.append("")
        body.append(f"**What**  {f.description}.")
        body.append(f"**Why it matters**  {_WHY.get(f.signal, '')}")
        body.append(f"**Where**  `{act.target}`"
                    + (f" — line {fix.line}" if fix and fix.line else ""))
        if f.evidence:
            body.append(f"**Evidence**  {f.evidence}")
        body.append(f"**Suggested owner**  {act.suggested_owner or 'unassigned'}  ·  "
                    f"**Effort**  {act.effort}")
        body.append("")
        if fix and fix.is_patch:
            body.append("**Proposed patch**")
            body.append("")
            body.append("```diff")
            body.append(fix.diff.rstrip("\n"))
            body.append("```")
            body.append(f"_{fix.explanation} (confidence {fix.confidence:.0%})_")
        elif fix:
            body.append(f"**Recommended fix**  {fix.explanation}")
            body.append("")
            body.append("_Correct value could not be derived automatically; "
                        "left for a maintainer to confirm._")
        else:
            body.append(f"**Recommended action**  {act.action}")

        return Ticket(
            id=ticket_id, finding_id=f.id, title=title, body="\n".join(body),
            labels=labels, target=act.target, suggested_owner=act.suggested_owner,
            effort=act.effort, priority=act.rank, score=act.score,
            has_patch=bool(fix and fix.is_patch),
        )


def _num(text: str) -> str:
    m = re.search(r"[0-9][0-9A-Za-z.*+!-]*", text or "")
    return m.group(0) if m else ""


def _short(text: str, n: int = 60) -> str:
    text = text.strip().rstrip(".")
    if len(text) <= n:
        return text
    cut = text[:n]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut + "…"
