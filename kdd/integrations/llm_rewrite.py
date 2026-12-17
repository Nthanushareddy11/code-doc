"""Optional LLM-assisted rewriting for the remediation *suggestion* cases.

The Remediation Agent drafts a mechanical patch when ground truth fixes the
value, and otherwise emits a worded suggestion for a human. This module lets an
LLM turn those suggestions into concrete proposed edits — without changing the
offline default behaviour.

The agent depends only on the small ``Rewriter`` protocol below. ``NullRewriter``
(the default) changes nothing, so the system still runs with no API key. A test
can inject a stub rewriter to exercise the wiring deterministically;
``AnthropicRewriter`` is the production implementation and is used only when a
key is explicitly supplied.
"""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Protocol

from ..models import DraftedFix, FixKind


class Rewriter(Protocol):
    def rewrite(self, fix: DraftedFix, context: str) -> str | None:
        """Return a concrete proposed edit for a suggestion, or None to skip."""
        ...


class NullRewriter:
    """Default: no LLM, suggestions are left as worded recommendations."""

    def rewrite(self, fix: DraftedFix, context: str) -> str | None:
        return None


def enrich(fixes: list[DraftedFix], rewriter: Rewriter,
           context_for: dict[str, str] | None = None) -> int:
    """Apply a rewriter to every SUGGESTION fix in place. Returns count enriched.

    The rewritten proposal is appended to the fix's explanation and the fix is
    tagged so a reviewer can see it came from an assisted rewrite; the kind stays
    SUGGESTION because it still wants human confirmation.
    """
    context_for = context_for or {}
    n = 0
    for fix in fixes:
        if fix.kind is not FixKind.SUGGESTION:
            continue
        proposal = rewriter.rewrite(fix, context_for.get(fix.finding_id, ""))
        if proposal:
            fix.explanation = f"{fix.explanation}\n\nProposed rewrite: {proposal}"
            n += 1
    return n


class AnthropicRewriter:
    """Production rewriter backed by the Anthropic API.

    Used only when a key is supplied. Kept dependency-free (urllib) so the base
    project needs no extra install.
    """

    def __init__(self, api_key: str | None = None,
                 model: str = "claude-sonnet-4-6", client=None) -> None:
        self.client = client
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.model = model

    def rewrite(self, fix: DraftedFix, context: str) -> str | None:
        prompt = (
            "You fix stale software documentation. Given a problem and the "
            "surrounding text, reply with ONLY the corrected sentence, no "
            f"preamble.\n\nProblem: {fix.explanation}\n\nContext:\n{context}"
        )
        # Prefer an injected client (shares one API path with the extractor and
        # is trivially stubbable in tests); fall back to a direct API call.
        if self.client is not None:
            try:
                return self.client.complete(prompt).strip() or None
            except Exception:
                return None
        if not self.api_key:
            return None
        return self._direct(prompt)

    def _direct(self, prompt: str) -> str | None:  # pragma: no cover - needs network
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps({
                "model": self.model,
                "max_tokens": 300,
                "messages": [{"role": "user", "content": prompt}],
            }).encode(),
            method="POST",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode())
        parts = [b.get("text", "") for b in body.get("content", []) if b.get("type") == "text"]
        text = " ".join(parts).strip()
        return text or None
