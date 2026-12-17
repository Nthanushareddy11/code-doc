# KDD-CoChange — Datasheet

**28,058 labelled instances from 17 real repositories.** Labels come entirely
from version history: no annotator, no heuristic, no detector output.

Built on the labelling protocol of **Liu, Xia, Lo, Yan & Li, "Just-In-Time
Obsolete Comment Detection and Update", IEEE Transactions on Software
Engineering 49(1), 2023** (DOI `10.1109/TSE.2021.3138909`).

---

## 1. The protocol, and why it was adopted

CUP² builds the largest dataset in this field — 4.2 million samples from 1,496
Java repositories — using one rule:

> Given a code change and an associated comment, the sample is **positive** if
> the comment was changed in that same commit (it was obsolete and the
> developer fixed it), and **negative** if the comment was left unchanged.

The developer's own edit is the label. That is what makes millions of samples
possible without annotation.

This dataset lifts the rule from *method comments* to *repository
documentation*, which is the level this project operates at:

> Given a commit that modifies code file **C**, and a documentation file **D**
> that references **C**, the instance is **positive** if **D** was modified in
> the same commit, and **negative** if it was not.

### Why this replaced an earlier attempt

An earlier dataset (KDD-Real) labelled a positive only when a documented path
was dead *and* a maintainer later removed it. That is far stricter than CUP²'s
rule, and it yielded **5 positives from 25 repositories** — too few to evaluate
anything. Adopting the published protocol raised that to **2,024 positives**
from 17 repositories, a 400× increase, with labels that are stronger because
they follow an established, peer-reviewed method.

---

## 2. Composition

| Repository | Instances | Positive | Repository | Instances | Positive |
| --- | ---: | ---: | --- | ---: | ---: |
| httpx | 3,943 | 63 | celery | 1,016 | 438 |
| flask | 3,850 | 131 | typer | 2,730 | 283 |
| click | 2,865 | 42 | attrs | 1,043 | 122 |
| typer | 2,730 | 283 | black | 592 | 33 |
| alembic | 2,527 | 154 | uvicorn | 775 | 42 |
| pydantic | 1,659 | 441 | requests | 207 | 1 |
| marshmallow | 1,512 | 40 | itsdangerous | 179 | 11 |
| werkzeug | 1,473 | 27 | jinja | 868 | 44 |
| gunicorn | 1,414 | 45 | starlette | 1,405 | 107 |
| **Total** | **28,058** | **2,024** | | | **7.2% positive** |

### Fields

| Field | Meaning |
| --- | --- |
| `repository`, `commit`, `commit_date` | provenance, so any row is checkable |
| `doc_path`, `code_path` | the documentation file and the code file it describes |
| `link_evidence` | why they are linked: path, module or symbol reference |
| `code_files_changed` | size of the commit, a useful control variable |
| `label` | positive / negative |
| `doc_changed_in_commit` | **the label restated — never use as a feature** |

`instances.csv` separates feature columns from label-revealing columns with a
header row, and `merge_cochange.py` exposes the same split programmatically.

### Verification

Any row can be checked in one command:

```bash
git -C <repo> show --name-only <commit>
```

A positive means both `doc_path` and `code_path` appear. Five random positives
were verified this way; all five held.

---

## 3. Known limitations

These are stated by Liu et al. for the original protocol and apply here too.

**Noisy negatives.** Some negatives are documentation that *should* have been
updated and was not — a missed update looks identical to a correct one. Liu et
al. treat this as minimal, citing Fluri et al. that over 97% of comment changes
occur in the same revision as the code, and report finding no mislabel in 200
manually checked samples.

**Class imbalance.** 7.2% positive here; CUP² reports roughly 1:38 (2.6%).
Their Section 8.2 is worth reading before "fixing" it: they tried a balanced
training set, balanced batch sampling, and focal loss. Balanced training pushed
recall to 67% but collapsed precision to 11%; focal loss pushed precision to
72% but recall to 5.7%. **None improved F1** over training on the raw
distribution. They conclude the obstacle is the inherent difficulty of
understanding code changes, not the sampling.

**Link map fixed at HEAD.** Documentation-to-code references are extracted once
at HEAD and applied across history, so links created or removed mid-history are
approximated.

**Co-change is not the same as inconsistency.** A documentation file may change
in the same commit for unrelated reasons. This is the price of an automatic
label, and it is the same price CUP² pays.

**Python only**, and the corpus is well-maintained libraries, which have less
decay than average.

---

## 4. What the numbers should be compared against

CUP²'s detector, OCD, achieves **precision 64.0%, recall 17.1%, F1 27.0%** on
their 4.2M-sample dataset (their Table 2), beating rule-based Fraco (17.4% F1)
and a Random Forest re-implementation (17.5% F1).

Two things follow. First, **recall of 17% is publishable** at a top journal for
this task — the problem is genuinely hard, and low recall with usable precision
is the accepted operating point. Liu et al. argue explicitly that precision
matters more than recall here, since a detector nobody trusts gets switched off.

Second, any figure from this project should be read against 27.0% F1 on real
co-change data, not against the higher numbers achievable on a small
synthetic benchmark.

---

## 5. Files

```
dataset/
  build_cochange.py    miner (one repository at a time)
  merge_cochange.py    consolidates batches, writes CSV with the feature split
  cochange/
    instances.jsonl    28,058 rows
    instances.csv      same, with features and label columns separated
    manifest.json      per-repository counts, protocol, limitations
```

Reproduce:

```bash
python dataset/build_cochange.py --repos /path/to/repo --out /tmp/cc_1
python dataset/merge_cochange.py --inputs /tmp/cc_* --out dataset/cochange
```

Contains no personal data beyond public commit hashes.
