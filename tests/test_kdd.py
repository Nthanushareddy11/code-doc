"""Unit tests. Run with:  python -m pytest tests -q   (or python tests/test_kdd.py)"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.claims.extract import RuleClaimExtractor
from kdd.claims.lexicon import (
    is_english_word,
    is_placeholder,
    looks_like_package,
)
from kdd.claims.verify import verify
from kdd.ingest.code_parser import GroundTruth, parse_python_file
from kdd.ingest.doc_parser import extract_references, parse_markdown
from kdd.ingest.repo import is_historical
from kdd.ingest.rst_parser import parse_rst
from kdd.models import ClaimType, DocUnit, EntityKind, Verdict


def doc(text: str, path: str = "README.md") -> DocUnit:
    return DocUnit(id=f"{path}#t", path=path, heading="t", level=1, text=text,
                   line_start=1, line_end=1)


def claims(text: str, path: str = "README.md"):
    return RuleClaimExtractor().extract(doc(text, path))[0]


def by_type(text: str, ctype: ClaimType) -> set[str]:
    return {c.subject for c in claims(text) if c.claim_type is ctype}


# -- code parsing -----------------------------------------------------------

def test_parses_module_class_function():
    src = "class A:\n    def m(self, x: int = 1) -> str:\n        return ''\n\ndef f():\n    pass\n"
    ents = parse_python_file("pkg/mod.py", src)
    kinds = {e.name: e.kind for e in ents}
    assert kinds["mod"] is EntityKind.MODULE
    assert kinds["A"] is EntityKind.CLASS
    assert kinds["m"] is EntityKind.METHOD
    assert kinds["f"] is EntityKind.FUNCTION
    m = next(e for e in ents if e.name == "m")
    assert "x: int = 1" in m.signature and m.signature.endswith("-> str")


def test_syntax_error_yields_nothing():
    assert parse_python_file("bad.py", "def (:\n") == []


# -- markdown / rst ---------------------------------------------------------

def test_markdown_sections_and_fence_masking():
    units = parse_markdown("d.md", "# A\n\ntext\n\n## B\n\n```\nsecret_symbol()\n```\n")
    assert [u.heading for u in units] == ["A", "B"]
    assert "secret_symbol" not in units[1].code_refs


def test_rst_hierarchy_from_underline_order():
    units = parse_rst("d.rst", "Top\n===\n\nbody\n\nSub\n---\n\nmore\n")
    assert [(u.heading, u.level) for u in units] == [("Top", 1), ("Sub", 2)]


def test_rst_roles_become_references():
    units = parse_rst("d.rst", "T\n=\n\nSee :func:`login` and ``Session``.\n")
    assert "login" in units[0].code_refs and "Session" in units[0].code_refs


def test_dotfile_paths_keep_leading_dot():
    refs, _ = extract_references("See `.github/CONTRIBUTING.md` for details.")
    assert ".github/CONTRIBUTING.md" in refs


def test_changelogs_excluded():
    assert is_historical("CHANGELOG.md")
    assert is_historical("docs/content/2010-news.md")
    assert is_historical("docs/news/entry.md")
    assert not is_historical("docs/user/quickstart.rst")


# -- lexicon ----------------------------------------------------------------

def test_lexicon_separates_english_from_packages():
    for word in ["authentication", "closing", "dependencies", "them",
                 "keep-alive", "Server-Name-Indication"]:
        assert is_english_word(word), word
    for pkg in ["pyyaml", "urllib3", "python-dateutil"]:
        assert looks_like_package(pkg) or not is_english_word(pkg), pkg


def test_placeholders_detected():
    assert is_placeholder("FOO_BAR") and is_placeholder("var/log/myapp.log")
    assert not is_placeholder("DATABASE_URL")


# -- claim extraction -------------------------------------------------------

def test_english_after_dependency_verb_is_not_a_claim():
    assert by_type("The endpoint requires authentication.", ClaimType.DEPENDENCY) == set()
    assert by_type("Use custom encodings if you need them.", ClaimType.DEPENDENCY) == set()


def test_versioned_and_coordinated_dependencies():
    got = by_type("The service requires flask 3.0 and pyyaml.", ClaimType.DEPENDENCY)
    assert {"flask", "pyyaml"} <= got


def test_pip_install_form():
    assert "requests" in by_type("Run `pip install requests` first.", ClaimType.DEPENDENCY)


def test_make_target_needs_code_span():
    assert by_type("We will make arrangements later.", ClaimType.COMMAND) == set()
    assert "build" in by_type("Build with `make build`.", ClaimType.COMMAND)


def test_urls_and_system_paths_are_not_repo_files():
    for text in ["Badge at img.shields.io/pypi/v/requests.svg here.",
                 "Logs go to var/log/upstart/app.log normally.",
                 "It speaks HTTP/1.1 by default."]:
        assert by_type(text, ClaimType.FILE_PATH) == set(), text


def test_call_form_recorded():
    cs = [c for c in claims("Call `login()` to begin.") if c.claim_type is ClaimType.SYMBOL]
    assert any(c.subject == "login" and c.form == "call" for c in cs)


# -- verification -----------------------------------------------------------

def gt_fixture() -> GroundTruth:
    return GroundTruth(
        dependencies={"flask": "==2.2.5", "requests": ""},
        env_keys={"DATABASE_URL"},
        symbols={"login": ["src/a.py::login"]},
        modules={"src.a"},
        files={"src/a.py", "docs/guide.md", ".github/x.yml"},
        commands={"build"},
        has_env_manifest=True,
    )


def v(text: str, ctype: ClaimType, subject: str, doc_path: str = "README.md"):
    c = next(x for x in claims(text, doc_path)
             if x.claim_type is ctype and x.subject == subject)
    return verify(c, gt_fixture(), doc_path)


def test_major_version_mismatch_is_violation():
    assert v("It requires flask 3.0.", ClaimType.DEPENDENCY, "flask").verdict is Verdict.VIOLATED


def test_matching_dependency_supported():
    assert v("Run `pip install requests`.", ClaimType.DEPENDENCY,
             "requests").verdict is Verdict.SUPPORTED


def test_missing_symbol_call_is_violation():
    assert v("Call `logout()` now.", ClaimType.SYMBOL, "logout").verdict is Verdict.VIOLATED


def test_bare_mention_is_never_a_violation():
    r = v("The `verbose` setting helps.", ClaimType.SYMBOL, "verbose")
    assert r.verdict is Verdict.UNRESOLVED


def test_config_key_unresolved_without_manifest():
    from kdd.claims.verify import _check_config_key
    from kdd.models import Claim

    gt = gt_fixture()
    gt.has_env_manifest = False
    gt.env_keys = set()
    c = Claim(id="x", doc_id="d", claim_type=ClaimType.CONFIG_KEY,
              subject="SOME_KEY", raw_text="")
    assert _check_config_key(c, gt).verdict is Verdict.UNRESOLVED


def test_path_resolves_relative_to_referring_document():
    from kdd.claims.verify import _resolve_path

    gt = GroundTruth(files={"docs/content/reference/settings.md"})
    assert _resolve_path("reference/settings.md",
                         "docs/content/configure.md", gt) is not None
    assert _resolve_path("nope/missing.md", "docs/content/configure.md", gt) is None


# -- scoring ----------------------------------------------------------------

def test_score_is_product_of_components_and_orders_desc():
    from kdd.ingest.graph import KnowledgeGraph
    from kdd.models import Finding, Signal
    from kdd.scoring import ScoringConfig, score_findings

    kg = KnowledgeGraph()
    fs = [
        Finding(id="a", signal=Signal.FRESHNESS, subject_id="x",
                description="", severity=0.2, confidence=1.0),
        Finding(id="b", signal=Signal.CLAIM_VIOLATION, subject_id="x",
                description="", severity=0.9, confidence=1.0),
    ]
    out = score_findings(fs, kg, ScoringConfig(use_criticality=False))
    assert out[0].id == "b"
    assert abs(out[0].score - 0.9 * 1.0 * 1.0) < 1e-6


def test_relevance_floor_suppresses():
    from kdd.models import Finding, Signal
    from kdd.scoring import ScoringConfig, filter_relevant

    f = Finding(id="a", signal=Signal.FRESHNESS, subject_id="x",
                description="", severity=0.01, confidence=0.01)
    f.score = 0.0001
    assert filter_relevant([f], ScoringConfig(min_score=0.05)) == []


if __name__ == "__main__":
    passed = failed = 0
    for name, fn in sorted(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            fn()
            passed += 1
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
    print(f"\n{passed} passed, {failed} failed")
    raise SystemExit(1 if failed else 0)
