"""Unit tests for the CoDocBench evaluation harness.

Uses a tiny inline fixture so it runs without the 31 MB external dataset.
Verifies the diff-aware drift rule: a docstring naming a symbol the commit
removed is drift; an updated docstring is not.
"""

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

_HARNESS = Path(__file__).resolve().parents[1] / "dataset" / "eval_codocbench.py"
spec = importlib.util.spec_from_file_location("eval_codocbench", _HARNESS)
ecb = importlib.util.module_from_spec(spec)
sys.modules["eval_codocbench"] = ecb
spec.loader.exec_module(ecb)


def test_diff_aware_flags_removed_symbol():
    old_code = "def f(x):\n    return getFirstTWforProfile(x)"
    new_code = "def f(x):\n    return getLastTWforProfile(x)"
    removed = ecb.code_symbols(old_code) - ecb.code_symbols(new_code)
    # old doc still names the removed symbol -> drift
    assert ecb.is_drifted(new_code, "uses getFirstTWforProfile", removed)
    # updated doc names the new symbol -> not drift
    assert not ecb.is_drifted(new_code, "uses getLastTWforProfile", removed)


def test_prose_only_change_is_not_flagged():
    old_code = "def f(x):\n    return x + 1"
    new_code = "def f(x):\n    return x + 2"           # no symbol removed
    removed = ecb.code_symbols(old_code) - ecb.code_symbols(new_code)
    assert not ecb.is_drifted(new_code, "adds one to x", removed)
    assert not ecb.is_drifted(new_code, "adds two to x", removed)


def test_evaluate_on_inline_fixture():
    records = [{
        "version_data": [
            {"code": "def f(x):\n    return oldHelper(x)",
             "docstring": "delegates to oldHelper"},
            {"code": "def f(x):\n    return newHelper(x)",
             "docstring": "delegates to newHelper"},
        ]
    }]
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
        for r in records:
            fh.write(json.dumps(r) + "\n")
        path = fh.name
    m = ecb.evaluate(path)
    b = m["balanced"]
    # stale pair (new code + old doc) flagged, aligned pair not
    assert b["tp"] == 1 and b["fp"] == 0
    assert b["precision"] == 1.0 and b["recall"] == 1.0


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
