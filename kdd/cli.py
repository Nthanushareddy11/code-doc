"""Command line interface.

    python -m kdd analyse <repo> [--json out.json] [--markdown out.md]
    python -m kdd graph   <repo> [--out graph.json]
    python -m kdd evaluate <repo> [<repo> ...]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .html_report import to_html
from .pipeline import Pipeline
from .report import to_json, to_markdown
from .scoring import ScoringConfig


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--min-score", type=float, default=0.05,
                   help="relevance floor below which findings are suppressed")
    p.add_argument("--inactivity-days", type=int, default=180,
                   help="days without a commit before a contributor is inactive")
    p.add_argument("--no-criticality", action="store_true",
                   help="disable the criticality prior (ablation)")
    p.add_argument("--llm", action="store_true",
                   help="enable LLM mode: LLM claim extraction (rule fallback) "
                        "and LLM rewriting of remediation suggestions. Requires "
                        "ANTHROPIC_API_KEY; falls back to the deterministic path "
                        "when no key is set.")


def _pipeline(args) -> Pipeline:
    cfg = ScoringConfig(
        min_score=args.min_score,
        use_criticality=not args.no_criticality,
    )
    return Pipeline(scoring=cfg, inactivity_days=args.inactivity_days,
                    use_llm=getattr(args, "llm", False))


def _write_tickets(result, out_dir: str) -> None:
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    index = ["# Knowledge decay tickets", "",
             f"Repository `{result.repo}` · {len(result.tickets)} tickets", "",
             "| ID | Priority | Title | Owner | Effort | Patch |",
             "| --- | ---: | --- | --- | --- | :---: |"]
    for t in result.tickets:
        owner = t.suggested_owner or "unassigned"
        index.append(f"| [{t.id}](./{t.id}.md) | {t.priority} | {t.title} "
                     f"| {owner} | {t.effort} | {'yes' if t.has_patch else '—'} |")
        header = (f"# {t.id} — {t.title}\n\n"
                  f"Labels: {', '.join(t.labels)}\n\n")
        (d / f"{t.id}.md").write_text(header + t.body + "\n", encoding="utf-8")
    (d / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")


def cmd_analyse(args) -> int:
    result = _pipeline(args).run(args.repo, plan_limit=args.top)

    if args.json:
        Path(args.json).write_text(to_json(result), encoding="utf-8")
        print(f"wrote {args.json}")
    if args.markdown:
        Path(args.markdown).write_text(to_markdown(result, top=args.top), encoding="utf-8")
        print(f"wrote {args.markdown}")
    if args.html:
        Path(args.html).write_text(to_html(result, top=args.top), encoding="utf-8")
        print(f"wrote {args.html}")
    if args.patch:
        Path(args.patch).write_text(result.patch, encoding="utf-8")
        n = sum(1 for x in result.fixes if x.is_patch)
        print(f"wrote {args.patch} ({n} applyable patch(es))")
    if args.tickets:
        _write_tickets(result, args.tickets)
        print(f"wrote {len(result.tickets)} ticket(s) to {args.tickets}/")
    if not (args.json or args.markdown or args.html):
        print(to_markdown(result, top=args.top))
    else:
        g = result.metrics["graph"]
        print(
            f"{g['code_entities']} entities, {g['doc_units']} doc units, "
            f"{len(result.findings_all)} raw findings, "
            f"{len(result.findings)} surfaced "
            f"({result.suppression_rate:.0%} suppressed)"
        )
    return 0


def cmd_ask(args) -> int:
    from .ask import run_ask
    return run_ask(args.repo, args.question)


def cmd_graph(args) -> int:
    result = _pipeline(args).run(args.repo)
    kg = result.graph
    payload = {
        "summary": kg.summary(),
        "nodes": [
            {"id": n, **{k: v for k, v in d.items()}}
            for n, d in kg.g.nodes(data=True)
        ],
        "edges": [
            {"source": u, "target": v, **d} for u, v, d in kg.g.edges(data=True)
        ],
    }
    out = args.out or "graph.json"
    Path(out).write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(f"wrote {out}: {kg.summary()}")
    return 0


def cmd_file_issues(args) -> int:
    from .integrations.github_issues import GitHubIssueFiler
    import os

    result = Pipeline(scoring=ScoringConfig(min_score=args.min_score)).run(args.repo)
    if not result.tickets:
        print("no tickets to file")
        return 0

    token = os.environ.get("GITHUB_TOKEN")
    filer = GitHubIssueFiler(args.github, token=token)
    if args.live and not token:
        print("--live requires GITHUB_TOKEN in the environment; doing a dry run")
    report = filer.file(result.tickets, live=args.live, limit=args.limit)

    if report.created:
        print(f"created {report.created} issue(s) in {args.github}"
              + (f", {report.failed} failed" if report.failed else ""))
        for o in report.outcomes:
            if o.url:
                print(f"  {o.ticket_id}  {o.url}")
    else:
        print(f"DRY RUN — would file {len(report.outcomes)} issue(s) to "
              f"{args.github} (pass --live with GITHUB_TOKEN to create them):")
        for o in report.outcomes:
            print(f"  {o.ticket_id}  [{', '.join(o.labels)}]  {o.title}")
    return 0


def cmd_evaluate(args) -> int:
    from .evaluate import run_evaluation, format_evaluation

    report = run_evaluation(args.repos, min_score=args.min_score)
    text = format_evaluation(report)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        Path(args.out).with_suffix(".json").write_text(
            json.dumps(report, indent=2, default=str), encoding="utf-8"
        )
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="kdd", description="Cross-Team Knowledge Decay Detector"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("analyse", help="run the full pipeline on one repository")
    p.add_argument("repo")
    p.add_argument("--json", help="write the machine-readable report here")
    p.add_argument("--markdown", help="write the human-readable report here")
    p.add_argument("--html", nargs="?", const="report.html",
                   help="write a self-contained HTML report here "
                        "(defaults to report.html)")
    p.add_argument("--patch", nargs="?", const="fixes.patch",
                   help="write the combined applyable diff of drafted fixes "
                        "(defaults to fixes.patch)")
    p.add_argument("--tickets", nargs="?", const="tickets",
                   help="write one Markdown ticket per finding into this "
                        "directory (defaults to ./tickets)")
    p.add_argument("--top", type=int, default=20)
    _add_common(p)
    p.set_defaults(func=cmd_analyse)

    p = sub.add_parser("file-issues",
                       help="file the generated tickets as GitHub Issues")
    p.add_argument("repo", help="local path to the repository to analyse")
    p.add_argument("--github", required=True, metavar="OWNER/NAME",
                   help="target GitHub repository for the issues")
    p.add_argument("--live", action="store_true",
                   help="actually create issues (needs GITHUB_TOKEN); "
                        "default is a dry run that prints what it would send")
    p.add_argument("--limit", type=int, default=10,
                   help="max issues to file (default 10)")
    _add_common(p)
    p.set_defaults(func=cmd_file_issues)

    p = sub.add_parser("ask",
                       help="chat with an LLM about a repo's knowledge decay, grounded in findings")
    p.add_argument("repo")
    p.add_argument("question", nargs="?", help="single question; omit for interactive")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("graph", help="export the knowledge graph")
    p.add_argument("repo")
    p.add_argument("--out")
    _add_common(p)
    p.set_defaults(func=cmd_graph)

    p = sub.add_parser("evaluate", help="run the evaluation harness")
    p.add_argument("repos", nargs="+")
    p.add_argument("--out")
    _add_common(p)
    p.set_defaults(func=cmd_evaluate)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, NotADirectoryError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
