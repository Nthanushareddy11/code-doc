"""Merge KDD-CoChange mining batches into one release."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["instance_id", "repository", "label", "commit", "commit_date",
          "doc_path", "code_path", "link_evidence", "code_files_changed",
          "doc_changed_in_commit"]

# Columns that reveal the label and must not be used as inputs.
LEAKY = {"label", "doc_changed_in_commit", "instance_id"}
FEATURES = [c for c in FIELDS if c not in LEAKY]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Merge KDD-CoChange batches")
    ap.add_argument("--inputs", nargs="+", required=True)
    ap.add_argument("--out", default=str(Path(__file__).parent / "cochange"))
    args = ap.parse_args(argv)

    rows: list[dict] = []
    seen: set[tuple] = set()
    for src in args.inputs:
        p = Path(src)
        f = p / "instances.jsonl" if p.is_dir() else p
        if not f.exists() or not f.stat().st_size:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            key = (r["repository"], r["commit"], r["doc_path"], r["code_path"])
            if key in seen:
                continue
            seen.add(key)
            rows.append(r)

    rows.sort(key=lambda r: (r["repository"], r["commit_date"]))
    for i, r in enumerate(rows, 1):
        r["instance_id"] = f"{r['repository']}-{i:06d}"

    by_repo: dict[str, dict[str, int]] = defaultdict(
        lambda: {"positive": 0, "negative": 0})
    for r in rows:
        by_repo[r["repository"]][r["label"]] += 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "instances.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    with (out / "instances.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["# FEATURES ->"] + [""] * (len(FEATURES) - 1)
                   + ["# LABEL / LEAKY - NOT INPUTS ->"] + [""] * (len(LEAKY) - 1))
        w.writerow(FEATURES + sorted(LEAKY))
        for r in rows:
            w.writerow([r.get(c, "") for c in FEATURES]
                       + [r.get(c, "") for c in sorted(LEAKY)])

    pos = sum(1 for r in rows if r["label"] == "positive")
    manifest = json.loads((Path(args.inputs[0]) / "manifest.json").read_text()) \
        if (Path(args.inputs[0]) / "manifest.json").exists() else {}
    manifest.update({
        "name": "KDD-CoChange",
        "generated": datetime.now(timezone.utc).isoformat(),
        "feature_columns": FEATURES,
        "leaky_columns_excluded_from_features": sorted(LEAKY),
        "repositories": [
            {"repository": k, **v, "total": v["positive"] + v["negative"]}
            for k, v in sorted(by_repo.items())
        ],
        "totals": {
            "instances": len(rows),
            "positive": pos,
            "negative": len(rows) - pos,
            "positive_rate": round(pos / len(rows), 4) if rows else 0.0,
            "repositories": len(by_repo),
        },
    })
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2),
                                       encoding="utf-8")

    t = manifest["totals"]
    print(f"KDD-CoChange: {t['instances']:,} instances "
          f"({t['positive']:,} positive, {t['negative']:,} negative, "
          f"{t['positive_rate']:.1%} positive) from {t['repositories']} repositories")
    for r in manifest["repositories"]:
        print(f"  {r['repository']:16} {r['total']:6,}  {r['positive']:5,} pos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
