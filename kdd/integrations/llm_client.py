"""Real LLM backends for the Knowledge Decay Detector.

The detector's core is deterministic and offline. On top of it, these clients
provide a *real* LLM for the optional claim extractor, the fix rewriter and the
interactive assistant. Four backends are supported and auto-detected, so the LLM
works out of the box in the most common setups without the user wiring anything:

  1. Claude CLI   - if the `claude` command (Claude Code) is on PATH. Needs no
                    API key in the environment; it uses whatever auth Claude Code
                    already has. This is the zero-config path.
  2. Anthropic    - if ANTHROPIC_API_KEY is set. Direct REST call.
  3. OpenAI       - if OPENAI_API_KEY is set. Direct REST call.
  4. Ollama       - if a local Ollama server answers on localhost:11434. Fully
                    local and free; model set by KDD_OLLAMA_MODEL (default llama3).

Every backend exposes the same tiny interface: ``complete(prompt) -> str`` and an
``available`` property. ``get_client()`` returns the first backend that is
actually usable, or None. Any object with a compatible ``complete`` method
(including a test stub) can be substituted anywhere a client is expected.

    client = get_client()          # first available real backend, or None
    if client:
        print(client.name, "->", client.complete("Say hi in three words"))
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request


# --------------------------------------------------------------------------
# 1. Claude CLI backend (zero-config when Claude Code is installed)
# --------------------------------------------------------------------------
class ClaudeCLIClient:
    name = "claude-cli"

    def __init__(self, model: str | None = None, timeout: int = 120) -> None:
        self.bin = shutil.which("claude")
        self.model = model or os.environ.get("KDD_CLAUDE_MODEL")
        self.timeout = timeout

    @property
    def available(self) -> bool:
        return bool(self.bin)

    def complete(self, prompt: str) -> str:
        if not self.bin:
            raise RuntimeError("claude CLI not found on PATH")
        cmd = [self.bin, "-p", prompt, "--max-turns", "1"]
        if self.model:
            cmd += ["--model", self.model]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
        if out.returncode != 0:
            raise RuntimeError(f"claude CLI failed: {out.stderr.strip()[:200]}")
        return out.stdout.strip()


# --------------------------------------------------------------------------
# 2. Anthropic REST backend
# --------------------------------------------------------------------------
class AnthropicClient:
    name = "anthropic"

    def __init__(self, api_key: str | None = None,
                 model: str = "claude-sonnet-4-5", max_tokens: int = 1024,
                 timeout: int = 60) -> None:
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.model = os.environ.get("KDD_ANTHROPIC_MODEL", model)
        self.max_tokens = max_tokens
        self.timeout = timeout

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def complete(self, prompt: str) -> str:  # pragma: no cover - needs network+key
        if not self.api_key:
            raise RuntimeError("no ANTHROPIC_API_KEY set")
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps({
                "model": self.model, "max_tokens": self.max_tokens,
                "messages": [{"role": "user", "content": prompt}],
            }).encode(), method="POST",
            headers={"x-api-key": self.api_key,
                     "anthropic-version": "2023-06-01",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode())
        return " ".join(b.get("text", "") for b in body.get("content", [])
                        if b.get("type") == "text").strip()


# --------------------------------------------------------------------------
# 3. OpenAI REST backend
# --------------------------------------------------------------------------
class OpenAIClient:
    name = "openai"

    def __init__(self, api_key: str | None = None,
                 model: str = "gpt-4o-mini", max_tokens: int = 1024,
                 timeout: int = 60) -> None:
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = os.environ.get("KDD_OPENAI_MODEL", model)
        self.max_tokens = max_tokens
        self.timeout = timeout

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def complete(self, prompt: str) -> str:  # pragma: no cover - needs network+key
        if not self.api_key:
            raise RuntimeError("no OPENAI_API_KEY set")
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps({
                "model": self.model, "max_tokens": self.max_tokens,
                "messages": [{"role": "user", "content": prompt}],
            }).encode(), method="POST",
            headers={"Authorization": f"Bearer {self.api_key}",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode())
        return body["choices"][0]["message"]["content"].strip()


# --------------------------------------------------------------------------
# 4. Ollama local backend (free, offline)
# --------------------------------------------------------------------------
class OllamaClient:
    name = "ollama"

    def __init__(self, model: str | None = None,
                 host: str = "http://localhost:11434", timeout: int = 120) -> None:
        self.model = model or os.environ.get("KDD_OLLAMA_MODEL", "llama3")
        self.host = os.environ.get("KDD_OLLAMA_HOST", host)
        self.timeout = timeout

    @property
    def available(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.host}/api/tags", timeout=2) as r:
                return r.status == 200
        except Exception:
            return False

    def complete(self, prompt: str) -> str:  # pragma: no cover - needs local server
        req = urllib.request.Request(
            f"{self.host}/api/generate",
            data=json.dumps({"model": self.model, "prompt": prompt,
                             "stream": False}).encode(),
            method="POST", headers={"content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode()).get("response", "").strip()


# --------------------------------------------------------------------------
# Auto-detection
# --------------------------------------------------------------------------
# Order of preference. ANTHROPIC/OPENAI keys win when explicitly set; otherwise
# the Claude CLI (zero-config) and a local Ollama are tried.
def _candidates() -> list:
    order = []
    if os.environ.get("ANTHROPIC_API_KEY"):
        order.append(AnthropicClient())
    if os.environ.get("OPENAI_API_KEY"):
        order.append(OpenAIClient())
    order.append(ClaudeCLIClient())
    order.append(OllamaClient())
    return order


def get_client(prefer: str | None = None):
    """Return the first available real LLM backend, or None.

    `prefer` (or the KDD_LLM_BACKEND env var) forces a specific backend:
    "anthropic", "openai", "claude-cli" or "ollama".
    """
    prefer = prefer or os.environ.get("KDD_LLM_BACKEND")
    registry = {"anthropic": AnthropicClient, "openai": OpenAIClient,
                "claude-cli": ClaudeCLIClient, "ollama": OllamaClient}
    if prefer:
        cls = registry.get(prefer)
        if cls is None:
            raise ValueError(f"unknown backend {prefer!r}")
        c = cls()
        return c if c.available else None
    for c in _candidates():
        if c.available:
            return c
    return None


def available_backends() -> list[str]:
    """Names of all backends that are currently usable (for diagnostics)."""
    return [c.name for c in _candidates() if c.available]
