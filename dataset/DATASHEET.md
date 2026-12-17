# KDD-Bench — Datasheet

A labelled benchmark for **organisation-level knowledge decay**: documentation
staleness, code–documentation drift, and expertise concentration, measured
together over the same repository.

Version 1.0 · schema `1.0` · reference date 2026-08-01

---

## 1. Motivation

### Why does this dataset exist?

Existing resources cover one decay channel each, and none covers the
organisation level:

| Resource | Labels | Granularity | People signal |
| --- | --- | --- | :---: |
| CoDocBench (Pai et al., MSR 2025) | code–documentation alignment | function | no |
| CodeSearchNet-derived CCI sets | comment–code inconsistency | method | no |
| Truck-factor studies (Avelino et al., 2019) | none — descriptive statistics | file | yes |
| **KDD-Bench** | staleness, drift, expertise | repository | yes |

Without a benchmark spanning all three, a system that fuses the signals cannot
be evaluated at all — which is why this system's first evaluation had to be
built alongside it.

### What task does it support?

Given a repository, detect decayed documentation and at-risk files, and rank
them. Scored as precision/recall against seeded defects, with a clean control
repository to measure the false-positive rate directly.

---

## 2. Composition

Two sizes are shipped. **KDD-Bench-L is the one to use for measurement**; the
original three-repository version is kept because it is small enough to read in
full.

### KDD-Bench-L (default)

**112 repositories, 900 seeded defects, 124 clean sections — 1,024 labelled rows.**

100 defective repositories, each drawing its package, dependency, version pair,
configuration key, function rename and Makefile target from parameter pools with
co-prime strides, so every repository gets a distinct *combination*. Plus **12
clean controls** with no seeded defects at all.

Every defect type appears exactly 100 times, which gives each channel real
statistical power: a per-type recall of 83/100 is a measurement, not an anecdote.

| Code | Signal | Count |
| --- | --- | ---: |
| D1–D5 | claim_violation | 100 each |
| D6 | reference_rot | 100 |
| D7 | freshness | 100 |
| D8 | contradiction | 100 |
| D9 | expertise_risk | 100 |

Build with `python dataset/build_bench_large.py --repos 100 --controls 12`.
Generation is deterministic given the seed and takes about five minutes.

### KDD-Bench (original, 3 repositories)

| Repository | Character | Seeded defects | Clean sections |
| --- | --- | ---: | ---: |
| `webservice` | dependency and symbol drift | 8 | 1 |
| `pipeline` | contradiction and freshness | 4 | 1 |
| `control` | accurate and current — **no defects** | 0 | 2 |
| **Total** | | **12** | **4** |

The control repositories are the most important part of both. Precision measured
only on defective repositories rewards a detector that flags everything; the
controls turn over-firing into a hard number.

### Defect taxonomy

Every seeded defect carries a code, so results break down by channel rather
than collapsing into one F1.

| Code | Signal | Description |
| --- | --- | --- |
| D1 | claim_violation | dependency removed from the manifest but still documented |
| D2 | claim_violation | dependency major version diverged from the manifest |
| D3 | claim_violation | function renamed in code, old name still documented |
| D4 | claim_violation | configuration key renamed, old key still documented |
| D5 | claim_violation | documented command has no matching Makefile target |
| D6 | reference_rot | documentation links to a path that does not exist |
| D7 | freshness | code changed repeatedly after the describing section was written |
| D8 | contradiction | two sections state incompatible values for the same fact |
| D9 | expertise_risk | sole author of a file is inactive |
| D10 | expertise_risk | knowledge concentrated in one active contributor |

### Files

```
dataset/
  build_dataset.py     generator (deterministic)
  score.py             scorer with per-defect-type breakdown
  manifest.json        totals, taxonomy, all answer keys
  RESULTS.md           bundled detector's scores
  repos/
    webservice/  pipeline/  control/
      ANSWER_KEY.json    per-repository ground truth
```

### Answer key schema

```json
{
  "schema_version": "1.0",
  "repository": "webservice",
  "positives": [
    {
      "defect_id": "webservice-D3-2",
      "type": "D3",
      "kind": "claim_violation",
      "category": "function renamed in code, old name still documented",
      "subject": "login",
      "note": "renamed to authenticate; README and architecture still say login()"
    }
  ],
  "negatives": [
    {"kind": "any", "subject": "docs/storage.md",
     "note": "accurate and current; must not be flagged"}
  ]
}
```

A detection matches a defect when its signal equals `kind` and `subject` appears
in the finding's subject, description or evidence. Deliberately permissive: the
benchmark tests whether the right problem was found, not whether it was phrased
a particular way.

---

## 3. Collection process

Repositories are **synthesised**, not scraped. Each is a real git repository
built by committing at controlled timestamps, so freshness lag and contributor
inactivity have genuine temporal structure rather than being simulated — the
detector reads real `git log` output.

Four fictional contributors, one deliberately inactive for 350 days. No real
personal data is present.

Generation is deterministic: same reference date, same commit graph, byte-identical
repositories on every run.

```bash
python dataset/build_dataset.py
python dataset/score.py --out dataset/RESULTS.md
```

---

## 4. Limitations

**Synthetic, so ceilings are optimistic.** Defects are cleanly separable in a
way real decay is not. Absolute numbers on KDD-Bench will exceed real-world
performance. It is for comparing detectors and catching regressions, not for
claiming field accuracy.

**Small.** Twelve defects across three repositories. Differences of one or two
detections are not significant. Report per-defect-type outcomes, not F1 alone.

**Python and Markdown only.** No reStructuredText, notebooks, or other
languages, though the detector handles reST on real repositories.

**Expertise labels are weak.** Three to four contributors is too few to measure
bus-factor precision. Only recall is reported for D9 and D10.

**Author-generated.** Defects were seeded by the same person who built the
detector, which risks favouring detectable defects. Mitigations: the taxonomy
was written from the literature before implementation; the control repository is
scored independently; and the detector is also audited manually on real
repositories where no labels exist.

---

## 5. Bundled detector results

On **KDD-Bench-L** (900 defects, 112 repositories):

| Signal group | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Documentation | 671 | 297 | 129 | 0.693 | 0.839 | 0.759 |
| Expertise | 100 | 0 | 0 | 1.000 | 1.000 | 1.000 |

**False positives on the twelve clean control repositories: 0.**

### Against baselines

| System | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 — freshness by file timestamp | 100 | 700 | 700 | 0.125 | 0.125 | 0.125 |
| B2 — flag every section | 100 | 1,148 | 700 | 0.080 | 0.125 | 0.098 |
| **Proposed system** | 671 | 297 | 129 | **0.693** | **0.839** | **0.759** |

6.1× the F1 of the stronger baseline, and the margin is in precision.

### Recall by defect type

| Code | Signal | Detected |
| --- | --- | ---: |
| D1 | dependency removed from manifest | 93/100 |
| D2 | dependency version diverged | 83/100 |
| D3 | function renamed | 95/100 |
| D4 | configuration key renamed | 100/100 |
| D5 | command with no Makefile target | 100/100 |
| D6 | dead path reference | 100/100 |
| D7 | freshness lag | 100/100 |
| D8 | cross-section contradiction | **0/100** |
| D9 | orphaned file | 100/100 |

**D8 fails completely, and only the per-type breakdown reveals it.** The
contradiction detector compares sections *within* a single file; this defect
states one port in `README.md` and a different port in `docs/deploy.md`, so it
spans two files and is invisible to the current implementation. At 100 out of
100 missed this is unambiguous — an architectural gap, not sampling noise. A
single aggregate F1 of 0.759 would have concealed an entire channel producing
nothing.

D2 at 83/100 is the second finding: version-drift detection misses roughly one
case in six, most often where the documented version string is written in prose
rather than as an explicit constraint.

## 6. Maintenance

Adding a defect type: extend `DEFECT_TYPES` in `build_dataset.py`, seed it in a
builder, and call `b.defect(code, subject, note)`. Bump `SCHEMA_VERSION` for any
change to the answer-key format.

Licence: same as the parent project. Contains no third-party code and no
personal data.
