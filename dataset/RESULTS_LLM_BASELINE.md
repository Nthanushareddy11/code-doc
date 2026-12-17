# Head-to-head: KDD detector vs. LLM baseline on CoDocBench

Sample: 40 records -> 80 labelled pairs from `test.jsonl`. LLM backend: **claude-cli**. Both systems scored by the same harness on identical inputs.

| System | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| KDD detector (symbol-reference rule) | 0.727 | 0.200 | 0.314 |
| LLM baseline (prompted) | 0.543 | 0.475 | 0.507 |

Detector confusion: TP=8 FP=3 FN=32 TN=37.  LLM: TP=19 FP=16 FN=21 TN=24.

## Reading this honestly

- **The LLM baseline stands in for C4RLLaMA / DocChecker**, which require GPU hardware and released weights not runnable here. It is a *neural* reference point on the same data, scored by the same harness on identical inputs — not those exact models.
- **Neither system dominates.** The deterministic rule is *more precise* (0.727 vs 0.543) and near-free, but *narrow*: on CoDocBench it only fires on symbol-reference drift, so it misses the behavioural rephrasings that make up most of this set (recall 0.200). The LLM catches more of those (recall 0.475) but hallucinates inconsistencies on aligned pairs too (16 false positives → precision 0.543). This is the honest trade: a cheap deterministic rule that is right when it speaks, vs. a model that speaks more often but is wrong more often.
- **Why recall looks low here but is 0.96 on KDD-Bench.** CoDocBench is a single-signal slice (one function vs. one docstring, dominated by behavioural edits). The symbol-reference rule is the *only* one of the system's signals that applies to that slice. On the full KDD-Bench, where the defect mix matches the signals the system actually targets (freshness, reference-rot, contradiction, symbol drift), documentation recall is 0.964. CoDocBench measures one narrow rule in isolation, on purpose — it is an external check that the rule is not overfit to the author-built benchmark, not a measure of the whole system.
- Sample size is 80 pairs; figures are indicative, not a leaderboard claim.
