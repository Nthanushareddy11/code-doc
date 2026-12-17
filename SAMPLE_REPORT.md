# Knowledge Decay Report

Repository: `/tmp/fixture_repo`  
Commit: `07299c741f96`  
Generated: 2026-09-17 06:21 UTC

## Corpus

| Quantity | Value |
| --- | ---: |
| Code files | 4 |
| Documentation files | 4 |
| Configuration files | 3 |
| Lines of code | 43 |
| Code entities | 12 |
| Documentation units | 12 |
| Contributors | 3 |
| Graph nodes / edges | 35 / 48 |
| Doc-to-code link coverage | 41.7% |

## Detection summary

| Signal | Raw | Surfaced |
| --- | ---: | ---: |
| Claim violation | 7 | 6 |
| Expertise risk | 1 | 1 |
| Freshness lag | 3 | 3 |
| Reference rot | 1 | 1 |
| **Total** | **12** | **11** |

Relevance filtering suppressed 8.3% of raw findings.

## Claim verification

| Metric | Value |
| --- | ---: |
| Sentences scanned | 23 |
| Sentences yielding a typed claim | 13 (56.5%) |
| Claims extracted | 20 |
| Supported | 13 |
| Violated | 7 |
| Unresolved (review queue) | 0 |
| Resolution rate | 100.0% |
| Violation rate among resolved | 35.0% |

Verdicts by claim type:

| Claim type | Supported | Violated | Unresolved |
| --- | ---: | ---: | ---: |
| command | 2 | 1 | 0 |
| config_key | 2 | 1 | 0 |
| dependency | 1 | 2 | 0 |
| file_path | 5 | 1 | 0 |
| symbol | 3 | 2 | 0 |

## Expertise risk

| Metric | Value |
| --- | ---: |
| Files scored | 8 |
| Mean active bus factor | 0.875 |
| Files at risk | 6 (75.0%) |
| Files with no active contributor | 1 |

## Ranked remediation plan (top 11)

| # | Score | Target | Action | Owner | Effort |
| ---: | ---: | --- | --- | --- | --- |
| 1 | 0.403 | `docs/architecture.md#overview` | Review this section against the code that changed and re-document it. | Asha Rao | medium |
| 2 | 0.356 | `README.md#usage` | Review this section against the code that changed and re-document it. | Asha Rao | medium |
| 3 | 0.252 | `README.md#usage` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |
| 4 | 0.231 | `src/legacy/importer.py` | Pair a second active contributor onto this file and record a walkthrough. | unassigned | high |
| 5 | 0.131 | `docs/architecture.md#storage-layer` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |
| 6 | 0.097 | `docs/architecture.md#session-layer` | Review this section against the code that changed and re-document it. | Asha Rao | medium |
| 7 | 0.096 | `docs/architecture.md#storage-layer` | Update or remove the dead references in this section. | Asha Rao | low |
| 8 | 0.077 | `docs/architecture.md#session-layer` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |
| 9 | 0.070 | `README.md#installation` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |
| 10 | 0.070 | `README.md#installation` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |
| 11 | 0.066 | `README.md#configuration` | Correct the claim violation statement in this section to match the code. | Asha Rao | low |

## Remediation output

| Metric | Value |
| --- | ---: |
| Ranked actions | 11 |
| Tickets generated | 11 |
| Fixes drafted | 7 |
| — applyable patches | 1 |
| — review suggestions | 6 |
| Auto-fixable rate | 9.1% |

## Drafted fixes (applyable)

Each patch below is generated from ground truth and validated with `git apply`. The combined diff is written to the patch file when `--patch` is passed.

**README.md** — Manifest pins flask==2.2.5; documentation stated 3.0. _(confidence 85%)_

```diff
--- a/README.md
+++ b/README.md
@@ -5,1 +5,1 @@
-The service requires flask 3.0 and pyyaml. Run `pip install requests` to add
+The service requires flask 2.2.5 and pyyaml. Run `pip install requests` to add
```

## Generated tickets

| ID | Priority | Title | Owner | Effort | Patch |
| --- | ---: | --- | --- | --- | :---: |
| KDD-001 | 1 | [freshness] 'Overview' in docs/architecture.md has not been updated for 280 days after the… | Asha Rao | medium | — |
| KDD-002 | 2 | [freshness] 'Usage' in README.md has not been updated for 380 days after the code it… | Asha Rao | medium | — |
| KDD-003 | 3 | [claim_violation] 'Usage' in README.md makes a symbol claim about 'login' that the code… | Asha Rao | low | — |
| KDD-004 | 4 | [expertise_risk] src/legacy/importer.py: no active contributor remains (active bus factor 0) | unassigned | high | — |
| KDD-005 | 5 | [claim_violation] 'Storage layer' in docs/architecture.md makes a file_path claim about… | Asha Rao | low | — |
| KDD-006 | 6 | [freshness] 'Session layer' in docs/architecture.md has not been updated for 280 days after… | Asha Rao | medium | — |
| KDD-007 | 7 | [reference_rot] 'Storage layer' in docs/architecture.md links to 1 path(s) that no longer exist | Asha Rao | low | — |
| KDD-008 | 8 | [claim_violation] 'Session layer' in docs/architecture.md makes a symbol claim about 'login' that… | Asha Rao | low | — |
| KDD-009 | 9 | [claim_violation] 'Installation' in README.md makes a dependency claim about 'flask' that the… | Asha Rao | low | yes |
| KDD-010 | 10 | [claim_violation] 'Installation' in README.md makes a dependency claim about 'pyyaml' that the… | Asha Rao | low | — |
| KDD-011 | 11 | [claim_violation] 'Configuration' in README.md makes a config_key claim about 'CACHE_TTL' that… | Asha Rao | low | — |

Full ticket bodies (Markdown, ready to paste into a tracker) are written to the tickets directory when `--tickets` is passed.

## Top findings in detail

### 0.403 — Freshness lag

'Overview' in docs/architecture.md has not been updated for 280 days after the code it describes changed

- Subject: `docs/architecture.md#overview`
- Severity 1.00 × confidence 1.00 × criticality 0.73
- Evidence: doc last modified 2025-10-05, src/auth/session.py last modified 2026-07-12

### 0.356 — Freshness lag

'Usage' in README.md has not been updated for 380 days after the code it describes changed

- Subject: `README.md#usage`
- Severity 1.00 × confidence 1.00 × criticality 0.65
- Evidence: doc last modified 2025-06-27, src/auth/session.py last modified 2026-07-12

### 0.252 — Claim violation

'Usage' in README.md makes a symbol claim about 'login' that the code contradicts

- Subject: `README.md#usage`
- Severity 0.60 × confidence 0.65 × criticality 0.65
- Evidence: documentation calls 'login()' but no such function or class is defined in the current tree

### 0.231 — Expertise risk

src/legacy/importer.py: no active contributor remains (active bus factor 0)

- Subject: `src/legacy/importer.py`
- Severity 1.00 × confidence 0.55 × criticality 0.56
- Evidence: 1 contributor(s) in history, 0 active in the last 180 days; primary: Dev Gone

### 0.131 — Claim violation

'Storage layer' in docs/architecture.md makes a file_path claim about 'docs/setup.md' that the code contradicts

- Subject: `docs/architecture.md#storage-layer`
- Severity 0.70 × confidence 0.95 × criticality 0.20
- Evidence: referenced path 'docs/setup.md' does not exist in the current tree

### 0.097 — Freshness lag

'Session layer' in docs/architecture.md has not been updated for 280 days after the code it describes changed

- Subject: `docs/architecture.md#session-layer`
- Severity 1.00 × confidence 0.90 × criticality 0.20
- Evidence: doc last modified 2025-10-05, src/auth/session.py::logout last modified 2026-07-12

### 0.096 — Reference rot

'Storage layer' in docs/architecture.md links to 1 path(s) that no longer exist

- Subject: `docs/architecture.md#storage-layer`
- Severity 0.60 × confidence 0.90 × criticality 0.20
- Evidence: broken targets: docs/setup.md

### 0.077 — Claim violation

'Session layer' in docs/architecture.md makes a symbol claim about 'login' that the code contradicts

- Subject: `docs/architecture.md#session-layer`
- Severity 0.60 × confidence 0.65 × criticality 0.20
- Evidence: documentation calls 'login()' but no such function or class is defined in the current tree

### 0.070 — Claim violation

'Installation' in README.md makes a dependency claim about 'flask' that the code contradicts

- Subject: `README.md#installation`
- Severity 0.85 × confidence 0.75 × criticality 0.11
- Evidence: documentation states flask ==3.0, manifest pins flask==2.2.5 (major version differs)

### 0.070 — Claim violation

'Installation' in README.md makes a dependency claim about 'pyyaml' that the code contradicts

- Subject: `README.md#installation`
- Severity 0.85 × confidence 0.75 × criticality 0.11
- Evidence: 'pyyaml' is documented as a requirement but appears in no manifest or import in the current tree

### 0.066 — Claim violation

'Configuration' in README.md makes a config_key claim about 'CACHE_TTL' that the code contradicts

- Subject: `README.md#configuration`
- Severity 0.75 × confidence 0.80 × criticality 0.11
- Evidence: documented configuration key 'CACHE_TTL' is declared in no configuration file and is read nowhere in the code

## Timings

| Stage | Seconds |
| --- | ---: |
| load | 0.01 |
| parse | 0.003 |
| graph | 0.001 |
| staleness | 0.0 |
| drift | 0.001 |
| expertise | 0.0 |
| fusion | 0.001 |
| total | 0.016 |

Throughput: 0.062 minutes per 10k LOC.
