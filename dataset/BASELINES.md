# Baseline Comparison

KDD-Bench, 3 repositories, documentation signals only. Micro-averaged.

| System | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 — Freshness by mtime | 2 | 15 | 8 | 0.118 | 0.200 | 0.148 |
| B2 — Flag everything | 2 | 25 | 8 | 0.074 | 0.200 | 0.108 |
| **Proposed system** | 8 | 2 | 2 | **0.800** | **0.800** | **0.800** |

B1 is the heuristic most teams reach for first: compare timestamps, no graph and no verification. B2 establishes the precision floor — any detector must beat simply reporting the entire corpus.
