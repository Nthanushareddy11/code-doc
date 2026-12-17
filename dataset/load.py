"""Loading and scoring KDD-Real correctly.

Three mistakes are easy to make with this dataset, and this module exists to
make all three hard:

1. **Treating it as a training set.** It is not. It is an *evaluation* set for
   a rule-based detector. With 5 positives against 1,046 negatives, any
   classifier trained on it learns to answer "negative" and scores 99.5%
   accuracy while detecting nothing.

2. **Leaking the label through provenance columns.** `family` records which
   mining rule produced a row, and each rule emits only one class (R1 and R4
   are positive by construction, N1 and N2 negative). `signal` is nearly as
   leaky. Both are audit metadata, not features. `feature_view()` drops them.

3. **Reporting accuracy.** On a 99.5% negative set, accuracy is meaningless.
   `score()` refuses to return it and reports positive-class precision and
   recall alongside the false-positive rate on the negative class, which is
   what actually matters for a tool people have to trust.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_PATH = Path(__file__).parent / "real" / "instances.jsonl"

# Columns that encode how the row was produced or what the verdict was. Every
# one of these trivially predicts the label:
#   family, signal   each mining rule emits a single class
#   fix_commit       only populated for positives, since only a defect gets fixed
#   evidence         generated prose that states the verdict outright
# They are retained in the file for auditing - a reader must be able to verify
# any instance against git - but they are not inputs.
PROVENANCE_COLUMNS = {
    "instance_id", "family", "signal", "label", "label_source",
    "fix_commit", "fix_date", "evidence",
}

# What is actually observable about an instance before any judgement is made:
# which repository, which document, what it references, at which commit.
FEATURE_COLUMNS = ["repository", "doc_path", "subject", "stale_commit"]


def load(path: str | Path = DEFAULT_PATH) -> list[dict]:
    p = Path(path)
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def feature_view(rows: list[dict]) -> list[dict]:
    """Rows with provenance removed, so nothing trivially predicts the label."""
    return [{k: r.get(k) for k in FEATURE_COLUMNS} for r in rows]


def labels(rows: list[dict]) -> list[int]:
    return [1 if r["label"] == "positive" else 0 for r in rows]


def class_balance(rows: list[dict]) -> dict[str, float | int]:
    pos = sum(1 for r in rows if r["label"] == "positive")
    n = len(rows)
    return {
        "instances": n,
        "positive": pos,
        "negative": n - pos,
        "positive_rate": round(pos / n, 5) if n else 0.0,
        "note": "0.5% positive. This reflects the real base rate of broken "
                "references in well-maintained projects, not a sampling error.",
    }


@dataclass
class Score:
    tp: int
    fp: int
    fn: int
    tn: int

    @property
    def precision(self) -> float:
        d = self.tp + self.fp
        return self.tp / d if d else 0.0

    @property
    def recall(self) -> float:
        d = self.tp + self.fn
        return self.tp / d if d else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0

    @property
    def false_positive_rate(self) -> float:
        """Share of correct documentation wrongly flagged.

        On a set this imbalanced this is the number that decides whether a
        team keeps the tool switched on.
        """
        d = self.fp + self.tn
        return self.fp / d if d else 0.0

    def as_dict(self) -> dict:
        return {
            "tp": self.tp, "fp": self.fp, "fn": self.fn, "tn": self.tn,
            "precision": round(self.precision, 4),
            "recall": round(self.recall, 4),
            "f1": round(self.f1, 4),
            "false_positive_rate": round(self.false_positive_rate, 5),
            "accuracy": "not reported - meaningless at 0.5% positive rate",
        }


def score(rows: list[dict], predicted_positive: set[str]) -> Score:
    """Score a detector's predictions.

    `predicted_positive` is the set of instance_ids the detector flagged.
    """
    s = Score(0, 0, 0, 0)
    for r in rows:
        flagged = r["instance_id"] in predicted_positive
        actual = r["label"] == "positive"
        if actual and flagged:
            s.tp += 1
        elif actual:
            s.fn += 1
        elif flagged:
            s.fp += 1
        else:
            s.tn += 1
    return s


def guard_training_use() -> None:
    raise RuntimeError(
        "KDD-Real is an evaluation set, not a training set. With 5 positives "
        "against 1,046 negatives, a model trained here learns the majority "
        "class. Use KDD-Bench for development and this set for measuring "
        "false alarms on real documentation."
    )


if __name__ == "__main__":
    rows = load()
    print(json.dumps(class_balance(rows), indent=2))
    print("\nfeature columns:", FEATURE_COLUMNS)
    print("dropped as provenance:", sorted(PROVENANCE_COLUMNS))
    sample = feature_view(rows)[0]
    print("\nexample feature row:")
    print(json.dumps(sample, indent=2)[:400])
