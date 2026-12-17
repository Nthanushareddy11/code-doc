# Evaluation Report

## Labelled evaluation — `/tmp/fixture_repo`

Seeded defects: 8. Raw findings 11, surfaced 11 (0.0% suppressed).

### Documentation signals (freshness, reference rot, contradiction, claim violation)

| Metric | Value |
| --- | ---: |
| True positives | 6 |
| False positives | 3 |
| False negatives | 1 |
| Precision | 0.667 |
| Recall | 0.857 |
| F1 | 0.750 |

Expertise signal recall: 1.000 (1 of 1 seeded). precision not measured: three contributors is too few to label.

True-negative leaks (accurate sections wrongly flagged): 0

### Ablation 1 — criticality prior

| Configuration | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| With criticality | 0.667 | 0.857 | 0.750 |
| Without criticality | 0.667 | 0.857 | 0.750 |

### Ablation 2 — relevance threshold sweep

| min_score | Surfaced | Suppressed | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 10 | 0.0% | 0.667 | 0.857 | 0.750 |
| 0.02 | 10 | 0.0% | 0.667 | 0.857 | 0.750 |
| 0.05 | 10 | 0.0% | 0.667 | 0.857 | 0.750 |
| 0.10 | 4 | 54.5% | 0.250 | 0.143 | 0.182 |
| 0.15 | 3 | 63.6% | 0.333 | 0.143 | 0.200 |
| 0.20 | 3 | 63.6% | 0.333 | 0.143 | 0.200 |
| 0.30 | 2 | 81.8% | 0.000 | 0.000 | 0.000 |

### Per-defect outcome

| Seeded defect | Signal | Detected |
| --- | --- | :---: |
| `docs/architecture.md` | reference_rot | yes |
| `login` | claim_violation | yes |
| `CACHE_TTL` | claim_violation | yes |
| `docs/architecture.md#session-layer` | freshness | yes |
| `flask` | claim_violation | yes |
| `pyyaml` | claim_violation | yes |
| `image` | claim_violation | no |
| `src/legacy/importer.py` | expertise_risk | yes |

## Unlabelled evaluation

| Repository | LOC | Doc units | Link coverage | Claims | Resolution | Raw | Surfaced | Suppressed | min/10k LOC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixture_repo | 43 | 12 | 41.7% | 19 | 100.0% | 11 | 11 | 0.0% | 0.0504 |
| requests | 12,023 | 157 | 40.1% | 129 | 31.0% | 95 | 47 | 50.5% | 0.007 |
| click | 28,581 | 260 | 65.0% | 438 | 40.4% | 171 | 117 | 31.6% | 0.0046 |
| gunicorn | 91,162 | 642 | 82.7% | 634 | 33.9% | 391 | 170 | 56.5% | 0.005 |

### Link strategy contribution

| Repository | by path | by symbol | by module | by lexical |
| --- | ---: | ---: | ---: | ---: |
| fixture_repo | 5 | 3 | 0 | 0 |
| requests | 0 | 35 | 0 | 41 |
| click | 4 | 145 | 0 | 83 |
| gunicorn | 5 | 95 | 17 | 440 |
