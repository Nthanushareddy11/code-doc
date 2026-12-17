"""Score the naive baselines against the full system on KDD-Bench.

Usage:
    python dataset/compare_baselines.py --out dataset/BASELINES.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.baselines import BASELINES  # noqa: E402
from kdd.evaluate import DOC_SIGNALS, PRF, score_against_key  # noqa: E402
from kdd.pipeline import Pipeline  # noqa: E402
from kdd.scoring import ScoringConfig  # noqa: E402


def evaluate(runner, repos: list[Path]) -> PRF:
    total = PRF()
    for repo in repos:
        key = json.loads((repo / "ANSWER_KEY.json").read_text())
        result = runner(str(repo))
        prf, _ = score_against_key(result, key, DOC_SIGNALS)
        total.tp += prf.tp
        total.fp += prf.fp
        total.fn += prf.fn
    return total


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description="Baseline comparison on KDD-Bench")
    ap.add_argument("--repos", default=str(here / "repos"))
    ap.add_argument("--min-score", type=float, default=0.05)
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    root = Path(args.repos)
    repos = sorted(p for p in root.iterdir()
                   if (p / "ANSWER_KEY.json").exists())
    if not repos:
        print(f"no benchmark repositories under {root}; run "
              f"dataset/build_dataset.py first", file=sys.stderr)
        return 1

    rows: list[tuple[str, PRF]] = []
    for code, (label, fn) in sorted(BASELINES.items()):
        rows.append((f"{code} — {label}", evaluate(fn, repos)))

    cfg = ScoringConfig(min_score=args.min_score)
    rows.append(("Proposed system", evaluate(Pipeline(scoring=cfg).run, repos)))

    lines = [
        "# Baseline Comparison",
        "",
        f"KDD-Bench, {len(repos)} repositories, documentation signals only. "
        f"Micro-averaged.",
        "",
        "| System | TP | FP | FN | Precision | Recall | F1 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, prf in rows:
        bold = "**" if label == "Proposed system" else ""
        lines.append(
            f"| {bold}{label}{bold} | {prf.tp} | {prf.fp} | {prf.fn} | "
            f"{bold}{prf.precision:.3f}{bold} | {bold}{prf.recall:.3f}{bold} | "
            f"{bold}{prf.f1:.3f}{bold} |"
        )
    lines += [
        "",
        "B1 is the heuristic most teams reach for first: compare timestamps, "
        "no graph and no verification. B2 establishes the precision floor — "
        "any detector must beat simply reporting the entire corpus.",
        "",
    ]
    text = "\n".join(lines)

    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
