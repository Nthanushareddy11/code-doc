"""Chat with a real LLM about a repository's knowledge decay.

`ask` runs the detector once, turns its findings into a compact context, and
lets you ask natural-language questions answered *from those findings* by a real
LLM backend (auto-detected: Claude CLI, Anthropic, OpenAI or local Ollama). The
answers are therefore grounded in what the detector actually found, not invented.

    python -m kdd ask /path/to/repo "which docs are most out of date?"
    python -m kdd ask /path/to/repo            # interactive session
"""
from __future__ import annotations

from .pipeline import AnalysisResult, Pipeline

SYSTEM = (
    "You are a documentation-health assistant. Answer ONLY from the findings "
    "below, which come from an automated knowledge-decay detector run on the "
    "user's repository. Be concrete: cite file paths and finding types. If the "
    "findings do not cover the question, say so plainly rather than guessing."
)


def build_context(result: AnalysisResult, limit: int = 40) -> str:
    m = result.metrics
    lines = [
        f"Repository: {result.repo}",
        f"Findings: {len(result.findings)} surfaced "
        f"({len(result.findings_all)} raw). "
        f"Documents: {m['files']['docs']}, code files: {m['files']['code']}.",
        "", "Top findings (ranked by criticality):",
    ]
    for i, f in enumerate(result.findings[:limit], 1):
        loc = f.subject_id + (f":{f.line}" if getattr(f, "line", None) else "")
        lines.append(f"{i}. [{f.signal.value}] {f.description}  ({loc})")
        if f.evidence:
            lines.append(f"   evidence: {f.evidence}")
    if result.tickets:
        lines.append("")
        lines.append("Drafted remediation (top tickets):")
        for t in result.tickets[:10]:
            lines.append(f"- {t.id} [{t.effort}] {t.title}"
                         + ("  (patch ready)" if t.has_patch else ""))
    return "\n".join(lines)


def answer(client, context: str, question: str) -> str:
    prompt = f"{SYSTEM}\n\n=== FINDINGS ===\n{context}\n\n=== QUESTION ===\n{question}"
    return client.complete(prompt)


def run_ask(repo: str, question: str | None = None, client=None) -> int:
    if client is None:
        from .integrations.llm_client import get_client, available_backends
        client = get_client()
        if client is None:
            print("This feature needs an LLM backend. Any one of these works:\n"
                  "  - install Claude Code (the `claude` command), or\n"
                  "  - set ANTHROPIC_API_KEY or OPENAI_API_KEY, or\n"
                  "  - run a local Ollama server (ollama serve).\n"
                  "The rest of the tool runs with no LLM at all.")
            return 1
        print(f"[LLM backend: {client.name}]")

    print(f"Analysing {repo} ...")
    result = Pipeline().run(repo)
    context = build_context(result)
    print(f"Found {len(result.findings)} findings. "
          f"Ask about them (Ctrl-D or 'quit' to exit).\n")

    def ask_one(q: str) -> None:
        try:
            print("\n" + answer(client, context, q).strip() + "\n")
        except Exception as exc:  # noqa: BLE001
            print(f"[LLM error: {exc}]")

    if question:
        ask_one(question)
        return 0
    while True:
        try:
            q = input("you> ").strip()
        except EOFError:
            print()
            break
        if q.lower() in {"quit", "exit"}:
            break
        if q:
            ask_one(q)
    return 0
