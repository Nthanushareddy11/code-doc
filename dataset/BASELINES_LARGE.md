# Baseline Comparison

KDD-Bench, 112 repositories, documentation signals only. Micro-averaged.

| System | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 — Freshness by mtime | 100 | 700 | 700 | 0.125 | 0.125 | 0.125 |
| B2 — Flag everything | 100 | 1148 | 700 | 0.080 | 0.125 | 0.098 |
| **Proposed system** | 671 | 297 | 129 | **0.693** | **0.839** | **0.759** |

B1 is the heuristic most teams reach for first: compare timestamps, no graph and no verification. B2 establishes the precision floor — any detector must beat simply reporting the entire corpus.
