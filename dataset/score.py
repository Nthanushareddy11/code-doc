"""Score a detector against KDD-Bench.

Reports micro-averaged precision and recall across all repositories, a
per-defect-type recall breakdown, and the false-positive rate on the clean
control. The per-type breakdown is the point: an aggregate F1 hides which decay
channel a detector actually handles, and the whole argument for this benchmark
is that the channels behave differently.

Usage:
    python dataset/score.py                       # score the bundled detector
    python dataset/score.py --repos dataset/repos --out dataset/RESULTS.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kdd.evaluate import DOC_SIGNALS, PRF, score_against_key  # noqa: E402
from kdd.models import Signal  # noqa: E402
from kdd.pipeline import Pipeline  # noqa: E402
from kdd.scoring import ScoringConfig  # noqa: E402

ALL_SIGNALS = set(Signal)


def score_repo(repo: Path, min_score: float) -> dict:
    key = json.loads((repo / "ANSWER_KEY.json").read_text())
    cfg = ScoringConfig(min_score=min_score)
    result = Pipeline(scoring=cfg).run(str(repo))

    doc_prf, doc_detail = score_against_key(result, key, DOC_SIGNALS)
    exp_prf, exp_detail = score_against_key(result, key, {Signal.EXPERTISE_RISK})

    # per-defect-type outcome, keyed by the D-code in the answer key
    per_type: dict[str, dict] = {}
    detail_by_subject = {d["expected"]: d for d in doc_detail + exp_detail}
    for pos in key["positives"]:
        row = detail_by_subject.get(pos["subject"])
        found = bool(row and row["found"])
        entry = per_type.setdefault(pos["type"], {"found": 0, "total": 0})
        entry["total"] += 1
        entry["found"] += int(found)

    return {
        "repository": key["repository"],
        "seeded": len(key["positives"]),
        "clean_sections": len(key["negatives"]),
        "documentation": doc_prf.as_dict(),
        "expertise": exp_prf.as_dict(),
        "surfaced": len(result.findings),
        "raw": len(result.findings_all),
        "per_type": per_type,
        "detail": doc_detail + exp_detail,
    }


def aggregate(rows: list[dict]) -> dict:
    doc, exp = PRF(), PRF()
    per_type: dict[str, dict] = {}
    for r in rows:
        for prf, key in ((doc, "documentation"), (exp, "expertise")):
            prf.tp += r[key]["tp"]
            prf.fp += r[key]["fp"]
            prf.fn += r[key]["fn"]
        for code, counts in r["per_type"].items():
            e = per_type.setdefault(code, {"found": 0, "total": 0})
            e["found"] += counts["found"]
            e["total"] += counts["total"]

    control = next((r for r in rows if r["seeded"] == 0), None)
    return {
        "documentation": doc.as_dict(),
        "expertise": exp.as_dict(),
        "per_type": per_type,
        "control_false_positives": control["surfaced"] if control else None,
    }


def render(rows: list[dict], agg: dict, manifest: dict, min_score: float) -> str:
    types = manifest["defect_types"]
    out: list[str] = []
    a = out.append

    a("# KDD-Bench Results")
    a("")
    a(f"Detector: bundled Cross-Team Knowledge Decay Detector, "
      f"`min_score={min_score}`.")
    a("")

    a("## Aggregate (micro-averaged)")
    a("")
    a("| Signal group | TP | FP | FN | Precision | Recall | F1 |")
    a("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for label, k in (("Documentation", "documentation"), ("Expertise", "expertise")):
        d = agg[k]
        a(f"| {label} | {d['tp']} | {d['fp']} | {d['fn']} | "
          f"{d['precision']:.3f} | {d['recall']:.3f} | {d['f1']:.3f} |")
    a("")
    if agg["control_false_positives"] is not None:
        a(f"False positives on the clean control repository: "
          f"**{agg['control_false_positives']}**.")
        a("")

    a("## Recall by defect type")
    a("")
    a("| Code | Signal | Description | Detected |")
    a("| --- | --- | --- | ---: |")
    for code in sorted(agg["per_type"], key=lambda c: int(c[1:])):
        c = agg["per_type"][code]
        meta = types.get(code, {})
        a(f"| {code} | {meta.get('signal', '')} | {meta.get('description', '')} "
          f"| {c['found']}/{c['total']} |")
    a("")

    a("## Per repository")
    a("")
    a("| Repository | Seeded | Raw | Surfaced | Precision | Recall | F1 |")
    a("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in rows:
        d = r["documentation"]
        a(f"| {r['repository']} | {r['seeded']} | {r['raw']} | {r['surfaced']} | "
          f"{d['precision']:.3f} | {d['recall']:.3f} | {d['f1']:.3f} |")
    a("")

    a("## Per defect")
    a("")
    a("| Repository | Defect | Detected |")
    a("| --- | --- | :---: |")
    for r in rows:
        for row in r["detail"]:
            a(f"| {r['repository']} | `{row['expected']}` | "
              f"{'yes' if row['found'] else 'no'} |")
    a("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description="Score a detector against KDD-Bench")
    ap.add_argument("--repos", default=str(here / "repos"))
    ap.add_argument("--manifest", default=str(here / "manifest.json"))
    ap.add_argument("--min-score", type=float, default=0.05)
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    manifest_path = Path(args.manifest)
    if not manifest_path.exists():
        print("dataset not built; run: python dataset/build_dataset.py", file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text())

    root = Path(args.repos)
    rows = [
        score_repo(root / r["name"], args.min_score)
        for r in manifest["repositories"]
        if (root / r["name"] / "ANSWER_KEY.json").exists()
    ]
    if not rows:
        print(f"no repositories found under {root}", file=sys.stderr)
        return 1

    agg = aggregate(rows)
    text = render(rows, agg, manifest, args.min_score)

    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        Path(args.out).with_suffix(".json").write_text(
            json.dumps({"aggregate": agg, "repositories": rows}, indent=2),
            encoding="utf-8")
        print(f"wrote {args.out}")
        d = agg["documentation"]
        print(f"documentation P={d['precision']:.3f} R={d['recall']:.3f} "
              f"F1={d['f1']:.3f}; control FPs={agg['control_false_positives']}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
