# KDD-Bench Results

Detector: bundled Cross-Team Knowledge Decay Detector, `min_score=0.05`.

## Aggregate (micro-averaged)

| Signal group | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Documentation | 8 | 2 | 2 | 0.800 | 0.800 | 0.800 |
| Expertise | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |

False positives on the clean control repository: **0**.

## Recall by defect type

| Code | Signal | Description | Detected |
| --- | --- | --- | ---: |
| D1 | claim_violation | dependency removed from the manifest but still documented | 1/1 |
| D2 | claim_violation | dependency major version diverged from the manifest | 1/1 |
| D3 | claim_violation | function renamed in code, old name still documented | 1/1 |
| D4 | claim_violation | configuration key renamed, old key still documented | 1/1 |
| D5 | claim_violation | documented command has no matching Makefile target | 0/1 |
| D6 | reference_rot | documentation links to a path that does not exist | 2/2 |
| D7 | freshness | code changed repeatedly after the describing section was written | 2/2 |
| D8 | contradiction | two sections state incompatible values for the same fact | 0/1 |
| D9 | expertise_risk | sole author of a file is inactive | 1/1 |
| D10 | expertise_risk | knowledge concentrated in one active contributor | 1/1 |

## Per repository

| Repository | Seeded | Raw | Surfaced | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| webservice | 8 | 11 | 10 | 0.750 | 0.857 | 0.800 |
| pipeline | 4 | 3 | 3 | 1.000 | 0.667 | 0.800 |
| control | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |

## Per defect

| Repository | Defect | Detected |
| --- | --- | :---: |
| webservice | `docs/architecture.md` | yes |
| webservice | `login` | yes |
| webservice | `CACHE_TTL` | yes |
| webservice | `docs/architecture.md#session-layer` | yes |
| webservice | `flask` | yes |
| webservice | `pyyaml` | yes |
| webservice | `image` | no |
| webservice | `src/legacy/importer.py` | yes |
| pipeline | `batch` | no |
| pipeline | `docs/overview.md` | yes |
| pipeline | `docs/overview.md#stages` | yes |
| pipeline | `etl/transform.py` | yes |
