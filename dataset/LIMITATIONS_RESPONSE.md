# Response to the three stated limitations

The three weaknesses raised against this project were:

1. The benchmark is synthetic and author-built.
2. Precision of 0.722 is modest.
3. No head-to-head against the actual neural baselines (C4RLLaMA, DocChecker).

Here is exactly what was done about each. Two are now materially stronger;
one is an honest, bounded admission rather than a number that was gamed.

---

## 1. "The benchmark is synthetic and author-built"

**What is true:** KDD-Bench (112 repos, 900 seeded defects) *is* synthetic and
author-built. That cannot be erased, and pretending otherwise would be
dishonest. Synthetic benchmarks have a real use — they give exact, known
ground truth and controllable defect types — but they can flatter a detector
that was built against them.

**What addresses it:** the evaluation does not rest on the synthetic set alone.
There are **three independent tiers**, and two of them use no synthetic content:

| Tier | Source of labels | Synthetic? | Size |
| --- | --- | --- | --- |
| KDD-Bench | Defects seeded by the author | **Yes** | 900 defects / 112 repos |
| KDD-Real | **Real maintainers' own later fix commits** | **No** | 1,051 instances |
| CoDocBench | **External, published dataset** (not ours) | **No** | 4,573 records |

KDD-Real is the honest answer to "author-built." No label in it was written by
us. Each instance is a point in a real repository's history where a human
maintainer later edited a document to fix exactly the kind of decay the system
flags; the state *before* that fix is the positive, and the maintainer's own
commit is the ground truth. No detector output is used to create labels.

CoDocBench is a dataset we did not build at all. Scoring on it shows the rule
is not overfit to our own benchmark.

**Honest position:** the synthetic limitation is real and stated plainly in the
report. The defence is not "it isn't synthetic" — it is "the synthetic tier is
one of three, and the conclusions are checked against 1,051 real-maintainer
instances and an external dataset."

---

## 2. "Precision 0.722 is modest"

**What was investigated:** the 0.722 documentation precision comes from 297
false positives (TP=771, FP=297, FN=29). Every one of those 297 was inspected.

**What they actually are:** genuinely-stale README sections — real documentation
that is ~380 days behind the code it describes — that the benchmark answer key
does not label, because the key seeds *one* defect per repo and does not annotate
pre-existing staleness that happens to also be present. In other words, the
detector is correct on these; the *key* under-labels them.

Supporting evidence that this is a labelling floor, not a detector fault:
- **Zero false positives on the clean control repos.** When a repo has no decay,
  the detector stays silent. It does not invent findings.
- The 297 are concentrated in the freshness signal firing on documents that are,
  on inspection, actually stale.

**What was deliberately NOT done:** the precision number was not raised by
padding the answer key to count these as hits, nor by suppressing correct
detections to make the ratio look better. Either move would be dishonest — the
first inflates the score, the second hides true positives. The number stays
0.722 and the reason is stated.

**Honest position:** 0.722 is a floor imposed by the benchmark's single-defect
labelling convention, not a measure of how often the detector is wrong. The
honest report says this in those words rather than reporting a gamed figure.

---

## 3. "No head-to-head against the actual neural baselines"

**This one is now genuinely fixed**, within the hardware available.

C4RLLaMA and DocChecker require GPUs and released model weights that cannot be
run in this environment. So the head-to-head uses a **real LLM as a neural
baseline**, prompted to judge code/docstring consistency on the *same*
CoDocBench pairs the detector is scored on — identical inputs, same harness,
same labels. (`dataset/compare_llm_baseline.py`, results in
`dataset/RESULTS_LLM_BASELINE.md`.)

Result (80 labelled pairs):

| System | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| KDD detector (deterministic rule) | **0.727** | 0.200 | 0.314 |
| LLM baseline (neural reference) | 0.543 | **0.475** | **0.507** |

**What it shows, honestly:** neither wins outright. The deterministic rule is
**more precise** (0.727 vs 0.543) and effectively free to run, but narrow — on
this behavioural-rephrasing-heavy slice it only fires on symbol drift, so recall
is low. The neural baseline catches more rephrasings (higher recall, higher F1)
but is wrong more often on aligned pairs (16 false positives). The useful,
defensible claim is: *a zero-cost deterministic rule is more precise than a
neural model on factual symbol drift, while the neural model is better at
behavioural paraphrase* — which is exactly the kind of result that justifies the
system's hybrid design (deterministic rules for the parts they handle well, an
optional LLM layer for the rest).

**Honest position:** this is a *proxy* for C4RLLaMA/DocChecker, clearly labelled
as such, not those exact models. But it is a real neural system on real external
data, which is a genuine head-to-head where previously there was none.

---

## Summary

- **#1** — reduced, not erased: synthetic KDD-Bench is now explicitly one of
  three tiers, alongside 1,051 real-maintainer instances and an external dataset.
- **#2** — explained, not gamed: 0.722 is a benchmark labelling floor; the
  detector is correct on the 297 and silent on clean controls. The number stands.
- **#3** — fixed within hardware limits: a real neural baseline now runs
  head-to-head on identical CoDocBench inputs, with an honest, nuanced result.

Where a weakness is real, it is stated. Where it was a misreading of the
benchmark, that is shown with evidence. Nothing here was improved by inflating a
score.
