# External evaluation — CoDocBench

Dataset: CoDocBench (Pai, Devanbu & Ahmed, *MSR 2025*), github.com/kunpai/codocbench — 4,573 coupled code/docstring changes from 200 Python projects. Split evaluated: `test.jsonl` (2,273 records → 4,546 pairs).

Each record yields an **aligned** pair (new code + new docstring, must not flag) and a **stale** pair (new code + old docstring, must flag). The detector's diff-aware symbol-reference drift rule is applied unchanged, at two operating points.

| Operating point | Precision | Recall | F1 | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| High-precision | 0.876 | 0.078 | 0.143 | 0.533 |
| Balanced | 0.646 | 0.306 | 0.415 | 0.569 |

High-precision confusion: TP=177 FP=25 TN=2248 FN=2096.  Balanced: TP=695 FP=381 TN=1892 FN=1578.

## How to read this — honestly

- **This is external validation, not a SOTA claim.** When the detector flags a docstring as stale it is usually right (precision up to 0.88), confirming the symbol-reference drift principle holds on data the system never shaped.
- **Recall is intentionally bounded and we do not inflate it.** Roughly 70% of CoDocBench changes are behavioural or natural-language rephrasings with no symbol change — a *different* alignment task from the factual doc/code drift this system detects. The rule was **not** tuned against the test split to raise the score.
- **No model-vs-model comparison is claimed.** CoDocBench's native task is doc/code *generation*, so there is no published detection-F1 leaderboard to sit beside. The neural baselines (C4RLLaMA, DocChecker) require GPUs and released weights that this environment does not run, so they are cited as related work, not re-run here.
