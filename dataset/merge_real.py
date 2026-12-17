"""Merge per-repository mining runs into one KDD-Real release.

Mining is run per repository so a slow repository cannot stall the whole batch.
This script consolidates those runs, deduplicates, and writes the release
manifest and a CSV view.

Usage:
    python dataset/merge_real.py --inputs /tmp/n_* --out dataset/real
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.1"

FAMILIES = {
    "R1": "dead path reference: a path named in a document, absent from the "
          "tree at that commit, present somewhere in repository history, and "
          "removed by a later documentation edit (positive)",
    "R2": "documented dependency version disagreeing with the manifest, "
          "corrected by a later edit (positive)",
    "R3": "WITHDRAWN: symbol-rename labelling did not reach usable precision "
          "under manual audit",
    "N1": "reference that resolves correctly at HEAD (negative)",
}


def load(paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    for p in paths:
        f = p / "instances.jsonl" if p.is_dir() else p
        if not f.exists() or not f.stat().st_size:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def dedupe(rows: list[dict]) -> list[dict]:
    seen: set[tuple] = set()
    out: list[dict] = []
    for r in rows:
        key = (r["repository"], r["family"], r["doc_path"],
               r["subject"].lstrip("."))
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Merge KDD-Real mining runs")
    ap.add_argument("--inputs", nargs="+", required=True)
    ap.add_argument("--out", default=str(Path(__file__).parent / "real"))
    args = ap.parse_args(argv)

    rows = dedupe(load([Path(p) for p in args.inputs]))
    for i, r in enumerate(rows, 1):
        r["instance_id"] = f"{r['repository']}-{r['family']}-{i}"

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    (out / "instances.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    fields = ["instance_id", "repository", "label", "family", "signal",
              "doc_path", "subject", "stale_commit", "fix_commit", "evidence"]
    with (out / "instances.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    by_repo: dict[str, dict[str, int]] = defaultdict(lambda: {"positive": 0, "negative": 0})
    by_family: dict[str, int] = defaultdict(int)
    for r in rows:
        by_repo[r["repository"]][r["label"]] += 1
        by_family[r["family"]] += 1

    manifest = {
        "name": "KDD-Real",
        "schema_version": SCHEMA_VERSION,
        "generated": datetime.now(timezone.utc).isoformat(),
        "labelling": (
            "Retrospective supervision. A maintainer's later correction supplies "
            "the label; no detector output is used at any point. A dead path "
            "reference additionally has to name a path that appears somewhere in "
            "the repository's git history, which is what separates genuine decay "
            "from illustrative example paths."
        ),
        "families": FAMILIES,
        "repositories": [
            {"repository": name, **counts,
             "total": counts["positive"] + counts["negative"]}
            for name, counts in sorted(by_repo.items())
        ],
        "totals": {
            "instances": len(rows),
            "positives": sum(1 for r in rows if r["label"] == "positive"),
            "negatives": sum(1 for r in rows if r["label"] == "negative"),
            "repositories": len(by_repo),
            "by_family": dict(by_family),
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")

    t = manifest["totals"]
    print(f"KDD-Real {SCHEMA_VERSION}: {t['instances']} instances "
          f"({t['positives']} positive, {t['negatives']} negative) "
          f"from {t['repositories']} repositories")
    for r in manifest["repositories"]:
        print(f"  {r['repository']:<10} {r['positive']:>2} pos  {r['negative']:>2} neg")
    print(f"\nwrote {out / 'instances.jsonl'} and instances.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
