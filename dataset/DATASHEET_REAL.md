# KDD-Real — Datasheet

Labelled knowledge-decay instances mined from **real open-source repositories**.
No synthetic content. Every label is supplied by a human maintainer's own later
correction, recorded in git.

Version 1.1 · schema `1.1`

---

## 1. Why this exists

There is **no Kaggle dataset and no public benchmark** for organisation-level
knowledge decay. This was verified, not assumed. The nearest resources each
cover one channel:

| Resource | Labels | Granularity | People signal |
| --- | --- | --- | :---: |
| CoDocBench (Pai et al., MSR 2025) | code–documentation alignment | function | no |
| CodeSearchNet-derived CCI sets | comment–code inconsistency | method | no |
| Truck-factor studies (Avelino et al., 2019) | none — descriptive only | file | yes |
| Kaggle code-metrics datasets | complexity, LOC | file | no |
| **KDD-Real** | documentation decay, verified in git | document | partial |

---

## 2. Labelling method: retrospective supervision

No repository is annotated for staleness, so labels have to come from somewhere
else. The principle used here:

> If a maintainer edits a document at commit **C** to remove a reference to a
> file that did not exist at **parent(C)**, then the documentation at
> parent(C) was provably stale — and a human confirmed it by fixing it.

The state at parent(C) becomes a positive instance. **No detector output is used
at any stage**, so evaluating the detector on this data is not circular.

Every instance records `stale_commit` and `fix_commit`, so any claim in this
dataset can be independently checked:

```bash
git -C <repo> log --all --oneline -1 -- <subject>     # it was once real
git -C <repo> cat-file -e <stale_commit>:<subject>    # absent when documented
git -C <repo> show <fix_commit> -- <doc_path>         # the human's correction
```

### The filter that made this work

The first mining run produced 19 "positives" of which manual audit found **2**
genuine. Documentation is saturated with paths that are not repository files:
example trees (`yourapplication/views.py`), virtualenv paths
(`.venv/bin/activate.fish`), user directories (`~/.zshrc`,
`Downloads/get-pip.py`), build artifacts, and even version ranges that parse
like paths (`2.6/3.3`).

Filtering on syntax alone could not separate these. The filter that worked:

**A genuine dead reference names a path that appears somewhere in the
repository's git history.** An example path never existed; a real file that
moved or was deleted did.

Adding that single check took precision from roughly 10% to 100% on manual
audit of the surviving instances.

---

## 3. Composition

**1,051 instances from 25 real repositories.** No synthetic content.

| Family | Label | Count |
| --- | --- | ---: |
| N2 | negative — reST role resolving correctly | 696 |
| N1 | negative — path reference resolving correctly | 350 |
| R1 | positive — dead path, later fixed by a maintainer | 5 |
| R4 | positive — dead path, still uncorrected | 0 |
| R5 | positive — unresolvable first-party role | 0 |
| **Total** | | **1,051** |

Repositories: aiohttp, alembic, anyio, attrs, black, celery, channels, click, datasets, flask, gunicorn, httpx, itsdangerous, jinja, marshmallow, numpydoc, pytest, requests, scrapy, sqlalchemy, starlette, tox, typer, uvicorn, werkzeug.

### The five positives, each verified by hand

| Repository | Dead reference | Document |
| --- | --- | --- |
| black | `the_black_code_style/index.rst` | `docs/faq.md` |
| black | `integrations/index.rst` | `docs/faq.md` |
| click | `.github/workflows/test-flask.yaml` | `docs/contributing.md` |
| gunicorn | `docs/source/settings.rst` | `CONTRIBUTING.md` |
| typer | `scripts/format-imports.sh` | `docs/contributing.md` |

Each was confirmed by checking that the path existed in history, was absent at
the documented commit, and was corrected later. gunicorn's
`docs/source/settings.rst` was removed in *"bump version to 24.0.0, remove
sphinx docs"* while `CONTRIBUTING.md` kept pointing at it.

### Why only five positives out of 1,051

This is the headline finding, not a shortfall. Well-maintained Python projects
have **very little** detectable documentation rot: roughly 0.5% of verifiable
references are broken. Six rounds of manual audit removed candidate classes
that looked like decay and were not:

| Rejected class | Example | Why it is not decay |
| --- | --- | --- |
| Example paths | `yourapplication/views.py` | never existed |
| User paths | `~/.zshrc`, `Downloads/get-pip.py` | outside the repository |
| Version ranges | `2.6/3.3` | parses like a path, is not one |
| Glob patterns | `CHANGES/*.rst` | a pattern, not a file |
| Directories | `extra/generic-init.d` | exists, but `ls-tree` lists files only |
| Stdlib roles | `` :mod:`json` `` | intersphinx link, not a first-party claim |
| Inherited members | `` :meth:`SelectorList.re` `` | defined in a base class elsewhere |
| Coroutines | `async def crawl_async` | a grep bug on my side, not decay |
| Changelog entries | `CHANGES/12580.rst` | describing the past is correct |

Every one of these produced false positives in an earlier run and was removed
after checking against git. The precision of the labelling method went from
roughly 10% to 100% on audit; the cost was recall.

### Families### Families

| Code | Meaning |
| --- | --- |
| R1 | dead path reference, later removed by a maintainer (positive) |
| R2 | documented version disagreeing with the manifest, later corrected (positive) |
| R3 | **withdrawn** — see below |
| N1 | reference resolving correctly at HEAD (negative) |

### R3 was implemented and then withdrawn

A symbol-rename family was built: documented `name()` calls that matched no
function or class in the tree and were later rewritten. It yielded 33 candidate
instances, which looked like good volume.

Manual audit showed the majority were mislabelled — method names (`.strip()`,
`.upper()`), standard-library classes (`RawConfigParser`), builtins (`super`),
and functions defined in the documents' own tutorial examples. Excluding all
four categories still left names like `println` and `extract` that were not
repository symbols.

The family is not emitted. **A benchmark with unreliable labels is worse than a
smaller honest one.** The code remains in `mine_real.py` with the reasoning, as
a negative result.

---

## 4. Files

```
dataset/
  mine_real.py         miner (git-only labelling)
  merge_real.py        consolidates per-repository runs
  real/
    instances.jsonl    one instance per line
    instances.csv      same data, spreadsheet-friendly
    manifest.json      totals, families, provenance
```

Reproduce:

```bash
for r in requests click gunicorn flask jinja black httpx typer; do
  python dataset/mine_real.py --repos /path/to/$r --out /tmp/n_$r
done
python dataset/merge_real.py --inputs /tmp/n_* --out dataset/real
```

---

## 4b. Known statistical problems — read this before using the data

An external review raised four issues. Three are correct and are addressed
here; the fourth rests on a misunderstanding of what the dataset is for.

### Severe class imbalance (correct)

5 positives against 1,046 negatives — **0.5% positive**. A classifier that
answers "negative" every time scores 99.5% accuracy and detects nothing.

**Not a sampling error.** After requiring that a referenced path must appear
somewhere in git history, six additional repositories (werkzeug, pytest, attrs,
scrapy, sqlalchemy, celery) yielded **zero** further positives. This is the
real base rate: broken references are rare in well-maintained projects.

**Consequence:** never report accuracy on this set. `dataset/load.py` refuses
to compute it and reports positive-class precision and recall alongside the
false-positive rate on the negative class instead.

### Label leakage through provenance columns (correct)

`family` perfectly determines `label` — R1 and R4 emit only positives, N1 and
N2 only negatives. A model given `family` learns `R1 → positive` and never
reads the documentation at all.

Auditing the file for this found two further leaks the review had not spotted:
`fix_commit` is populated only for positives, because only a defect gets
fixed; and `evidence` is generated prose that states the verdict outright.

**Fix:** these columns remain in the file, because a reader must be able to
verify any instance against git. They are excluded from the feature view:

```python
from dataset.load import load, feature_view
rows = load()
X = feature_view(rows)   # repository, doc_path, subject, stale_commit only
```

No remaining feature column separates the classes: `subject` and
`stale_commit` have zero overlap simply because instances are distinct, not
because they encode the label.

### One signal dominates (correct)

Every positive is `reference_rot`. The claim-violation and expertise channels
contributed none. This is stated in the limitations below and is why per-channel
results are reported rather than an aggregate.

### "Not equivalent to the paper's dataset" (correct, and intended)

CoDocBench holds 40,688 items as consecutive `(code, comment)` version pairs.
KDD-Real is not a reproduction of it and does not claim to be. CoDocBench
labels *function-level code-comment alignment*; this dataset labels
*repository-level documentation reference validity*, which no existing dataset
covers. They are complementary, and CoDocBench remains the planned external
comparison.

### What this dataset is, and is not

**It is** an evaluation set for a rule-based detector: does the system find
decay that real maintainers agreed was decay, and how often does it flag
documentation that is fine?

**It is not** a training set. `dataset/load.py` exposes `guard_training_use()`
which raises with an explanation. Use KDD-Bench for development.

## 5. Limitations — read before citing

**Small.** Five positives. This supports case-study analysis and regression
testing, not statistically meaningful precision/recall. Do not report an F1 on
five instances.

**Class imbalance.** 5 positives against 73 negatives. The negatives are useful
on their own — they measure the false-positive rate on documentation that is
genuinely correct — but the ratio is not a natural base rate.

**One channel only.** All positives are R1 dead path references. R2 produced
none in this corpus, and the expertise channel cannot be labelled this way at
all, because departures leave no correcting commit.

**Recall is unknown and probably low.** The method only finds decay that
somebody eventually fixed *and* fixed by deleting a reference. Documentation
that is still stale today, or was corrected by rewriting rather than removing,
is invisible.

**Popular Python repositories only.** Well-maintained projects have less decay
than average, which is one reason the yield is low. This is a biased sample in
the direction of *understating* the problem.

---

## 6. How to use it alongside KDD-Bench

The two datasets answer different questions, and the project uses both:

| | KDD-Bench (synthetic) | KDD-Real (mined) |
| --- | --- | --- |
| Labels | seeded, exact | human corrections in git |
| Size | 12 defects | 5 positives, 73 negatives |
| Channels | all three | documentation only |
| Realism | low | high |
| Good for | precision/recall, regression, per-channel breakdown | face validity, false-positive rate on real docs |

Report both. KDD-Bench gives measurable numbers; KDD-Real shows the system
finds decay that real maintainers agreed was decay.

Contains no personal data beyond public commit metadata, and no third-party
code — only references to public repositories by URL and commit hash.
