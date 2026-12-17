"""Tests for the optional LLM mode.

A stub client (no network, deterministic) exercises the full LLM path: LLM claim
extraction and LLM rewriting of remediation suggestions. The default pipeline
and the no-key case are verified to stay on the deterministic path.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.pipeline import Pipeline

REPO = str(Path(__file__).resolve().parents[1] / "dataset" / "repos" / "webservice")


class StubClient:
    """Stands in for AnthropicClient — same .complete(prompt) interface."""

    def __init__(self):
        self.calls = 0

    def complete(self, prompt: str) -> str:
        self.calls += 1
        if "Extract atomic factual claims" in prompt:
            return ('[{"type":"dependency","subject":"flask",'
                    '"detail":"requires flask 3.0"}]')
        return "Update the flask requirement to 2.2.5 to match the manifest."


def test_default_pipeline_is_deterministic_no_llm():
    r = Pipeline().run(REPO)
    assert r.metrics["llm"]["enabled"] is False
    assert r.metrics["llm"]["extractor"] == "rule"


def _no_backends(monkey_env=True):
    """Force every LLM backend to be unavailable, deterministically."""
    import shutil
    from kdd.integrations import llm_client as lc
    saved_env = {k: os.environ.pop(k, None) for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "KDD_LLM_BACKEND")}
    saved_which = shutil.which
    saved_ollama = lc.OllamaClient.available
    shutil.which = lambda *_a, **_k: None            # no claude CLI
    lc.OllamaClient.available = property(lambda self: False)  # no local ollama

    def restore():
        shutil.which = saved_which
        lc.OllamaClient.available = saved_ollama
        for k, v in saved_env.items():
            if v is not None:
                os.environ[k] = v
    return restore


def test_use_llm_without_backend_falls_back_safely():
    # use_llm=True but NO backend available -> must not crash, stays on rule path
    restore = _no_backends()
    try:
        r = Pipeline(use_llm=True).run(REPO)
        assert r.metrics["llm"]["extractor"] == "rule"
        assert r.metrics["llm"]["enabled"] is False
        assert len(r.findings) > 0            # still fully functional
    finally:
        restore()


def test_llm_mode_with_stub_client_runs_both_paths():
    stub = StubClient()
    r = Pipeline(use_llm=True, llm_client=stub).run(REPO)
    assert r.metrics["llm"]["enabled"] is True
    assert r.metrics["llm"]["extractor"] == "llm"
    # the stub rewrote every suggestion-type fix
    assert r.metrics["llm"]["suggestions_rewritten"] >= 1
    assert stub.calls > 0
    assert any("Proposed rewrite:" in f.explanation for f in r.fixes)


def test_get_client_returns_none_when_no_backend():
    from kdd.integrations.llm_client import get_client, available_backends
    restore = _no_backends()
    try:
        assert available_backends() == []
        assert get_client() is None
    finally:
        restore()


def test_get_client_prefers_explicit_backend():
    # with a key present, forcing a backend by name returns that backend
    from kdd.integrations.llm_client import get_client
    os.environ["ANTHROPIC_API_KEY"] = "sk-test"
    try:
        c = get_client(prefer="anthropic")
        assert c is not None and c.name == "anthropic"
    finally:
        os.environ.pop("ANTHROPIC_API_KEY", None)



def test_real_backend_smoke():
    """If a real LLM backend is available, a trivial completion must work.
    Skips cleanly when none is configured, so CI without an LLM still passes."""
    from kdd.integrations.llm_client import get_client
    c = get_client()
    if c is None:
        return  # no backend in this environment; nothing to assert
    out = c.complete("Reply with exactly the word: PONG")
    assert isinstance(out, str) and out.strip() != ""

if __name__ == "__main__":
    passed = failed = 0
    for name, fn in sorted(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            fn(); passed += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
    print(f"\n{passed} passed, {failed} failed")
    raise SystemExit(1 if failed else 0)
