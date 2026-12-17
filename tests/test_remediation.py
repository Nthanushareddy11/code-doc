"""Remediation Agent tests (Phase 5).

Runs the full pipeline against the bundled `webservice` fixture, which is a real
git repository with seeded decay, and checks that drafted fixes and tickets are
correct. The dependency defect (docs say flask 3.0, manifest pins 2.2.5) is the
patchable case; the missing-symbol and dead-link defects are the suggestion case.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.agents.remediation import RemediationAgent
from kdd.models import FixKind
from kdd.pipeline import Pipeline

REPO = str(Path(__file__).resolve().parents[1] / "dataset" / "repos" / "webservice")


def _result():
    return Pipeline().run(REPO)


def test_pipeline_emits_tickets_and_fixes():
    r = _result()
    assert r.tickets, "every surfaced finding should yield a ticket"
    assert len(r.tickets) == len(r.actions)
    assert r.metrics["remediation"]["tickets"] == len(r.tickets)


def test_every_action_links_a_ticket():
    r = _result()
    for act in r.actions:
        assert act.ticket_id and act.ticket_id.startswith("KDD-")
    ids = [t.id for t in r.tickets]
    assert len(ids) == len(set(ids)), "ticket ids must be unique"


def test_dependency_violation_produces_applyable_patch():
    r = _result()
    patches = [x for x in r.fixes if x.kind is FixKind.PATCH]
    assert patches, "the flask major-version drift must draft a patch"
    dep = next(x for x in patches if "flask" in x.before.lower())
    assert "3.0" in dep.before and "2.2.5" in dep.after
    assert dep.diff.startswith("--- a/") and "+++ b/" in dep.diff


def test_combined_patch_applies_with_git():
    r = _result()
    assert r.patch.strip(), "a combined patch should be produced"
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "repo"
        subprocess.run(["git", "clone", "-q", REPO, str(dst)], check=True)
        (Path(tmp) / "fix.patch").write_text(r.patch, encoding="utf-8")
        check = subprocess.run(
            ["git", "apply", "--check", str(Path(tmp) / "fix.patch")],
            cwd=str(dst), capture_output=True, text=True,
        )
        assert check.returncode == 0, f"patch did not apply: {check.stderr}"


def test_missing_symbol_is_suggestion_not_patch():
    r = _result()
    sugg = [x for x in r.fixes if x.kind is FixKind.SUGGESTION]
    assert any("login" in x.explanation for x in sugg), \
        "the missing login() symbol must be a review suggestion, never auto-patched"


def test_patch_tickets_carry_the_diff():
    r = _result()
    patched = [t for t in r.tickets if t.has_patch]
    assert patched, "at least one ticket should carry a patch"
    for t in patched:
        assert "```diff" in t.body and "auto-fixable" in t.labels


def test_plan_limit_is_respected():
    r = _result()
    agent = RemediationAgent()
    plan = agent.plan(
        r.findings, r.graph, r.snapshot, r.ground_truth,
        claim_results=[], limit=3,
    )
    assert len(plan.actions) <= 3
    assert len(plan.tickets) == len(plan.actions)


# --- D8: cross-file contradiction detection ------------------------------

def test_cross_file_port_contradiction_is_detected():
    """README 'default port is X' vs deploy 'runs on port Y' — different files,
    different phrasings — must be caught (the D8 gap)."""
    from pathlib import Path as _P
    repo = _P(__file__).resolve().parents[1] / "dataset" / "repos_large" / "archive-svc-021"
    if not repo.exists():
        return  # large benchmark not built in this checkout
    r = Pipeline().run(str(repo))
    contra = [f for f in r.findings if f.signal.value == "contradiction"]
    assert contra, "cross-file port contradiction must surface"
    joined = " ".join(f.description + " " + f.evidence for f in contra).lower()
    assert "port" in joined
    assert "8290" in joined and "9300" in joined, "both conflicting ports cited"


def test_same_value_across_files_is_not_flagged():
    """Consistent docs must not raise a contradiction (guards precision)."""
    import tempfile
    from kdd.agents.staleness import StalenessAgent
    from kdd.ingest.graph import build_graph
    from kdd.ingest.code_parser import ingest_code
    from kdd.ingest.doc_parser import ingest_docs
    from kdd.ingest.repo import load_repo

    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        (base / "docs").mkdir()
        (base / "README.md").write_text("The service runs on port 8080.\n")
        (base / "docs" / "deploy.md").write_text("The default port is 8080.\n")
        subprocess.run(["git", "init", "-q", d], check=True)
        subprocess.run(["git", "-C", d, "add", "-A"], check=True)
        subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c",
                        "user.name=t", "commit", "-qm", "x"], check=True)
        snap = load_repo(d)
        entities, gt = ingest_code(snap)
        docs = ingest_docs(snap)
        kg = build_graph(snap, entities, docs, gt)
        contra = [f for f in StalenessAgent().detect_contradictions(kg)]
        assert not contra, "identical values across files must not contradict"


# --- integrations: GitHub filing + LLM rewrite ---------------------------

def test_github_filer_dry_run_builds_payloads_without_network():
    from kdd.integrations.github_issues import GitHubIssueFiler
    r = _result()
    filer = GitHubIssueFiler("acme/docs", token=None)   # no token -> dry run
    report = filer.file(r.tickets, live=True, limit=5)   # live ignored without token
    assert report.created == 0 and report.failed == 0
    assert 0 < len(report.outcomes) <= 5
    for o in report.outcomes:
        assert o.dry_run and o.url is None and o.title


def test_github_filer_rejects_bad_repo():
    from kdd.integrations.github_issues import GitHubIssueFiler
    try:
        GitHubIssueFiler("not-a-repo")
    except ValueError:
        return
    raise AssertionError("expected ValueError for malformed repo")


def test_llm_rewrite_enriches_only_suggestions():
    from kdd.integrations.llm_rewrite import enrich, NullRewriter
    from kdd.models import FixKind
    r = _result()

    class StubRewriter:
        def rewrite(self, fix, context):
            return "Use `authenticate()` instead of `login()`."

    suggestions = [f for f in r.fixes if f.kind is FixKind.SUGGESTION]
    patches = [f for f in r.fixes if f.kind is FixKind.PATCH]
    before = [f.explanation for f in patches]

    n = enrich(r.fixes, StubRewriter())
    assert n == len(suggestions) and n > 0
    for f in suggestions:
        assert "Proposed rewrite:" in f.explanation
    # patches must be untouched
    assert [f.explanation for f in patches] == before
    # NullRewriter (default, offline) changes nothing
    assert enrich(r.fixes, NullRewriter()) == 0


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
