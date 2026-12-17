"""Flatten a KDD-Bench manifest's per-repository answer keys into one CSV.

Produces the columns:
    repository, defect_id, type, signal, category, subject, label, note

Each seeded defect becomes a `positive` row; each clean control section becomes
a `negative` row that must not be flagged. The rows are generated from the
manifest that `build_bench_large.py` writes, so the CSV always corresponds to a
real, regenerable benchmark (rebuild with the same --seed to materialise the
repositories).

    python dataset/make_answer_key_csv.py \
        --manifest dataset/manifest_large.json \
        --out dataset/KDD_BENCH_answer_key.csv
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

COLS = ["repository", "defect_id", "type", "signal", "category",
        "subject", "label", "note"]
NEG_CATEGORY = "accurate and current documentation"
NEG_NOTE = "accurate and current; must not be flagged"


def rows_from_manifest(manifest: dict):
    keys = manifest.get("answer_keys", {})
    for repo in sorted(keys):
        k = keys[repo]
        for d in k.get("positives", []):
            yield [repo, d.get("defect_id", ""), d.get("type", ""),
                   d.get("kind", ""), d.get("category", ""),
                   d.get("subject", ""), "positive", d.get("note", "")]
        for n in k.get("negatives", []):
            yield [repo, "", "", n.get("kind", "any"), NEG_CATEGORY,
                   n.get("subject", ""), "negative", n.get("note", NEG_NOTE)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Flatten a KDD-Bench manifest to CSV")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    rows = list(rows_from_manifest(manifest))

    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)

    pos = sum(1 for r in rows if r[6] == "positive")
    neg = len(rows) - pos
    t = manifest.get("totals", {})
    print(f"wrote {args.out}")
    print(f"  {len(rows)} records  ({pos} positive, {neg} negative)  "
          f"from {t.get('repositories', '?')} repositories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
