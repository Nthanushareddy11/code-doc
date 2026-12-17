# KDD-Bench Results

Detector: bundled Cross-Team Knowledge Decay Detector, `min_score=0.05`.

## Aggregate (micro-averaged)

| Signal group | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Documentation | 771 | 297 | 29 | 0.722 | 0.964 | 0.826 |
| Expertise | 100 | 0 | 0 | 1.000 | 1.000 | 1.000 |

False positives on the clean control repository: **0**.

## Recall by defect type

| Code | Signal | Description | Detected |
| --- | --- | --- | ---: |
| D1 | claim_violation | dependency removed from the manifest but still documented | 93/100 |
| D2 | claim_violation | dependency major version diverged from the manifest | 83/100 |
| D3 | claim_violation | function renamed in code, old name still documented | 95/100 |
| D4 | claim_violation | configuration key renamed, old key still documented | 100/100 |
| D5 | claim_violation | documented command has no matching Makefile target | 100/100 |
| D6 | reference_rot | documentation links to a path that does not exist | 100/100 |
| D7 | freshness | code changed repeatedly after the describing section was written | 100/100 |
| D8 | contradiction | two sections state incompatible values for the same fact | 100/100 |
| D9 | expertise_risk | sole author of a file is inactive | 100/100 |

## Per repository

| Repository | Seeded | Raw | Surfaced | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| archive-control-006 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| archive-svc-021 | 9 | 12 | 11 | 0.667 | 0.750 | 0.706 |
| archive-svc-053 | 9 | 13 | 13 | 0.700 | 0.875 | 0.778 |
| archive-svc-085 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| audit-svc-013 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| audit-svc-045 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| audit-svc-077 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| auth-control-007 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| auth-svc-002 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| auth-svc-034 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| auth-svc-066 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| auth-svc-098 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| billing-svc-000 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| billing-svc-032 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| billing-svc-064 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| billing-svc-096 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| catalog-svc-006 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| catalog-svc-038 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| catalog-svc-070 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| consent-svc-024 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| consent-svc-056 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| consent-svc-088 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| dedupe-control-004 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| dedupe-svc-027 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| dedupe-svc-059 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| dedupe-svc-091 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| feeds-control-011 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| feeds-svc-022 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| feeds-svc-054 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| feeds-svc-086 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| forecast-svc-026 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| forecast-svc-058 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| forecast-svc-090 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| gateway-svc-012 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| gateway-svc-044 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| gateway-svc-076 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| identity-svc-019 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| identity-svc-051 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| identity-svc-083 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| ingest-svc-005 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| ingest-svc-037 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| ingest-svc-069 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| inventory-svc-016 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| inventory-svc-048 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| inventory-svc-080 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| mailer-svc-003 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| mailer-svc-035 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| mailer-svc-067 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| mailer-svc-099 | 9 | 12 | 11 | 0.700 | 0.875 | 0.778 |
| metrics-control-010 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| metrics-svc-009 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| metrics-svc-041 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| metrics-svc-073 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| notify-control-005 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| notify-svc-008 | 9 | 13 | 12 | 0.800 | 1.000 | 0.889 |
| notify-svc-040 | 9 | 12 | 11 | 0.778 | 0.875 | 0.824 |
| notify-svc-072 | 9 | 13 | 12 | 0.800 | 1.000 | 0.889 |
| payments-control-000 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| payments-svc-007 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| payments-svc-039 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| payments-svc-071 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| pricing-svc-018 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| pricing-svc-050 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| pricing-svc-082 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| profile-control-003 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| profile-svc-014 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| profile-svc-046 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| profile-svc-078 | 9 | 12 | 11 | 0.700 | 0.875 | 0.778 |
| reports-svc-004 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| reports-svc-036 | 9 | 12 | 11 | 0.700 | 0.875 | 0.778 |
| reports-svc-068 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| roster-svc-025 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| roster-svc-057 | 9 | 12 | 11 | 0.700 | 0.875 | 0.778 |
| roster-svc-089 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| scheduler-svc-010 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| scheduler-svc-042 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| scheduler-svc-074 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| search-control-002 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| search-svc-001 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| search-svc-033 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| search-svc-065 | 9 | 12 | 12 | 0.667 | 0.750 | 0.706 |
| search-svc-097 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| session-svc-031 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| session-svc-063 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| session-svc-095 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| shipping-svc-017 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| shipping-svc-049 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| shipping-svc-081 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| storage-svc-011 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| storage-svc-043 | 9 | 12 | 11 | 0.667 | 0.750 | 0.706 |
| storage-svc-075 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| tagging-svc-023 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| tagging-svc-055 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| tagging-svc-087 | 9 | 12 | 11 | 0.667 | 0.750 | 0.706 |
| telemetry-control-001 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| telemetry-svc-020 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| telemetry-svc-052 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| telemetry-svc-084 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| throttle-svc-029 | 9 | 14 | 14 | 0.727 | 1.000 | 0.842 |
| throttle-svc-061 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| throttle-svc-093 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| translate-control-009 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| translate-svc-028 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| translate-svc-060 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| translate-svc-092 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| webhook-svc-030 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| webhook-svc-062 | 9 | 13 | 12 | 0.700 | 0.875 | 0.778 |
| webhook-svc-094 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| workflow-control-008 | 0 | 0 | 0 | 0.000 | 0.000 | 0.000 |
| workflow-svc-015 | 9 | 12 | 11 | 0.700 | 0.875 | 0.778 |
| workflow-svc-047 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |
| workflow-svc-079 | 9 | 14 | 13 | 0.727 | 1.000 | 0.842 |

## Per defect

| Repository | Defect | Detected |
| --- | --- | :---: |
| archive-svc-021 | `docs/architecture.md` | yes |
| archive-svc-021 | `login` | yes |
| archive-svc-021 | `BACKOFF_BASE` | yes |
| archive-svc-021 | `docs/architecture.md#core-layer` | yes |
| archive-svc-021 | `click` | no |
| archive-svc-021 | `anyio` | no |
| archive-svc-021 | `lint` | yes |
| archive-svc-021 | `port` | yes |
| archive-svc-021 | `src/archive/legacy.py` | yes |
| archive-svc-053 | `docs/architecture.md` | yes |
| archive-svc-053 | `attach` | yes |
| archive-svc-053 | `LOCK_TTL` | yes |
| archive-svc-053 | `docs/architecture.md#core-layer` | yes |
| archive-svc-053 | `celery` | yes |
| archive-svc-053 | `packaging` | no |
| archive-svc-053 | `release` | yes |
| archive-svc-053 | `port` | yes |
| archive-svc-053 | `src/archive/legacy.py` | yes |
| archive-svc-085 | `docs/architecture.md` | yes |
| archive-svc-085 | `dispatch` | yes |
| archive-svc-085 | `TRACE_LEVEL` | yes |
| archive-svc-085 | `docs/architecture.md#core-layer` | yes |
| archive-svc-085 | `aiohttp` | yes |
| archive-svc-085 | `yarl` | yes |
| archive-svc-085 | `docs` | yes |
| archive-svc-085 | `port` | yes |
| archive-svc-085 | `src/archive/legacy.py` | yes |
| audit-svc-013 | `docs/architecture.md` | yes |
| audit-svc-013 | `unpack` | yes |
| audit-svc-013 | `TRACE_LEVEL` | yes |
| audit-svc-013 | `docs/architecture.md#core-layer` | yes |
| audit-svc-013 | `marshmallow` | yes |
| audit-svc-013 | `orjson` | yes |
| audit-svc-013 | `docs` | yes |
| audit-svc-013 | `port` | yes |
| audit-svc-013 | `src/audit/legacy.py` | yes |
| audit-svc-045 | `docs/architecture.md` | yes |
| audit-svc-045 | `normalise` | yes |
| audit-svc-045 | `SHARD_KEY` | yes |
| audit-svc-045 | `docs/architecture.md#core-layer` | yes |
| audit-svc-045 | `sqlalchemy` | yes |
| audit-svc-045 | `pendulum` | yes |
| audit-svc-045 | `lint` | yes |
| audit-svc-045 | `port` | yes |
| audit-svc-045 | `src/audit/legacy.py` | yes |
| audit-svc-077 | `docs/architecture.md` | yes |
| audit-svc-077 | `validate` | yes |
| audit-svc-077 | `WORKER_COUNT` | yes |
| audit-svc-077 | `docs/architecture.md#core-layer` | yes |
| audit-svc-077 | `jinja2` | yes |
| audit-svc-077 | `h11` | yes |
| audit-svc-077 | `release` | yes |
| audit-svc-077 | `port` | yes |
| audit-svc-077 | `src/audit/legacy.py` | yes |
| auth-svc-002 | `docs/architecture.md` | yes |
| auth-svc-002 | `fetch` | yes |
| auth-svc-002 | `FLUSH_EVERY` | yes |
| auth-svc-002 | `docs/architecture.md#core-layer` | yes |
| auth-svc-002 | `numpy` | yes |
| auth-svc-002 | `humanize` | yes |
| auth-svc-002 | `bench` | yes |
| auth-svc-002 | `port` | yes |
| auth-svc-002 | `src/auth/legacy.py` | yes |
| auth-svc-034 | `docs/architecture.md` | yes |
| auth-svc-034 | `unpack` | yes |
| auth-svc-034 | `IDLE_TIMEOUT` | yes |
| auth-svc-034 | `docs/architecture.md#core-layer` | yes |
| auth-svc-034 | `pytest` | yes |
| auth-svc-034 | `sniffio` | yes |
| auth-svc-034 | `deploy` | yes |
| auth-svc-034 | `port` | yes |
| auth-svc-034 | `src/auth/legacy.py` | yes |
| auth-svc-066 | `docs/architecture.md` | yes |
| auth-svc-066 | `normalise` | yes |
| auth-svc-066 | `BATCH_LIMIT` | yes |
| auth-svc-066 | `docs/architecture.md#core-layer` | yes |
| auth-svc-066 | `flask` | yes |
| auth-svc-066 | `filelock` | yes |
| auth-svc-066 | `package` | yes |
| auth-svc-066 | `port` | yes |
| auth-svc-066 | `src/auth/legacy.py` | yes |
| auth-svc-098 | `docs/architecture.md` | yes |
| auth-svc-098 | `validate` | yes |
| auth-svc-098 | `LOG_PATH` | yes |
| auth-svc-098 | `docs/architecture.md#core-layer` | yes |
| auth-svc-098 | `tornado` | yes |
| auth-svc-098 | `frozenlist` | yes |
| auth-svc-098 | `bench` | yes |
| auth-svc-098 | `port` | yes |
| auth-svc-098 | `src/auth/legacy.py` | yes |
| billing-svc-000 | `docs/architecture.md` | yes |
| billing-svc-000 | `login` | yes |
| billing-svc-000 | `CACHE_TTL` | yes |
| billing-svc-000 | `docs/architecture.md#core-layer` | yes |
| billing-svc-000 | `flask` | yes |
| billing-svc-000 | `pyyaml` | yes |
| billing-svc-000 | `image` | yes |
| billing-svc-000 | `port` | yes |
| billing-svc-000 | `src/billing/legacy.py` | yes |
| billing-svc-032 | `docs/architecture.md` | yes |
| billing-svc-032 | `attach` | yes |
| billing-svc-032 | `REGION_NAME` | yes |
| billing-svc-032 | `docs/architecture.md#core-layer` | yes |
| billing-svc-032 | `tornado` | yes |
| billing-svc-032 | `humanize` | yes |
| billing-svc-032 | `publish` | yes |
| billing-svc-032 | `port` | yes |
| billing-svc-032 | `src/billing/legacy.py` | yes |
| billing-svc-064 | `docs/architecture.md` | yes |
| billing-svc-064 | `dispatch` | yes |
| billing-svc-064 | `PAGE_SIZE` | yes |
| billing-svc-064 | `docs/architecture.md#core-layer` | yes |
| billing-svc-064 | `pillow` | yes |
| billing-svc-064 | `sniffio` | yes |
| billing-svc-064 | `seed` | yes |
| billing-svc-064 | `port` | yes |
| billing-svc-064 | `src/billing/legacy.py` | yes |
| billing-svc-096 | `docs/architecture.md` | yes |
| billing-svc-096 | `publish` | yes |
| billing-svc-096 | `UPLOAD_ROOT` | yes |
| billing-svc-096 | `docs/architecture.md#core-layer` | yes |
| billing-svc-096 | `pydantic` | yes |
| billing-svc-096 | `filelock` | yes |
| billing-svc-096 | `image` | yes |
| billing-svc-096 | `port` | yes |
| billing-svc-096 | `src/billing/legacy.py` | yes |
| catalog-svc-006 | `docs/architecture.md` | yes |
| catalog-svc-006 | `compute` | yes |
| catalog-svc-006 | `UPLOAD_ROOT` | yes |
| catalog-svc-006 | `docs/architecture.md#core-layer` | yes |
| catalog-svc-006 | `attrs` | yes |
| catalog-svc-006 | `filelock` | yes |
| catalog-svc-006 | `package` | yes |
| catalog-svc-006 | `port` | yes |
| catalog-svc-006 | `src/catalog/legacy.py` | yes |
| catalog-svc-038 | `docs/architecture.md` | yes |
| catalog-svc-038 | `schedule` | yes |
| catalog-svc-038 | `FLUSH_EVERY` | yes |
| catalog-svc-038 | `docs/architecture.md#core-layer` | yes |
| catalog-svc-038 | `httpx` | no |
| catalog-svc-038 | `frozenlist` | yes |
| catalog-svc-038 | `bench` | yes |
| catalog-svc-038 | `port` | yes |
| catalog-svc-038 | `src/catalog/legacy.py` | yes |
| catalog-svc-070 | `docs/architecture.md` | yes |
| catalog-svc-070 | `emit` | yes |
| catalog-svc-070 | `IDLE_TIMEOUT` | yes |
| catalog-svc-070 | `docs/architecture.md#core-layer` | yes |
| catalog-svc-070 | `starlette` | no |
| catalog-svc-070 | `colorama` | yes |
| catalog-svc-070 | `deploy` | yes |
| catalog-svc-070 | `port` | yes |
| catalog-svc-070 | `src/catalog/legacy.py` | yes |
| consent-svc-024 | `docs/architecture.md` | yes |
| consent-svc-024 | `normalise` | yes |
| consent-svc-024 | `UPLOAD_ROOT` | yes |
| consent-svc-024 | `docs/architecture.md#core-layer` | yes |
| consent-svc-024 | `numpy` | yes |
| consent-svc-024 | `cytoolz` | yes |
| consent-svc-024 | `image` | yes |
| consent-svc-024 | `port` | yes |
| consent-svc-024 | `src/consent/legacy.py` | yes |
| consent-svc-056 | `docs/architecture.md` | yes |
| consent-svc-056 | `validate` | yes |
| consent-svc-056 | `FLUSH_EVERY` | yes |
| consent-svc-056 | `docs/architecture.md#core-layer` | yes |
| consent-svc-056 | `pytest` | yes |
| consent-svc-056 | `msgpack` | yes |
| consent-svc-056 | `publish` | yes |
| consent-svc-056 | `port` | yes |
| consent-svc-056 | `src/consent/legacy.py` | yes |
| consent-svc-088 | `docs/architecture.md` | yes |
| consent-svc-088 | `submit` | yes |
| consent-svc-088 | `IDLE_TIMEOUT` | yes |
| consent-svc-088 | `docs/architecture.md#core-layer` | yes |
| consent-svc-088 | `flask` | yes |
| consent-svc-088 | `arrow` | yes |
| consent-svc-088 | `seed` | yes |
| consent-svc-088 | `port` | yes |
| consent-svc-088 | `src/consent/legacy.py` | yes |
| dedupe-svc-027 | `docs/architecture.md` | yes |
| dedupe-svc-027 | `compute` | yes |
| dedupe-svc-027 | `SHARD_KEY` | yes |
| dedupe-svc-027 | `docs/architecture.md#core-layer` | yes |
| dedupe-svc-027 | `scrapy` | yes |
| dedupe-svc-027 | `certifi` | yes |
| dedupe-svc-027 | `bundle` | yes |
| dedupe-svc-027 | `port` | yes |
| dedupe-svc-027 | `src/dedupe/legacy.py` | yes |
| dedupe-svc-059 | `docs/architecture.md` | yes |
| dedupe-svc-059 | `schedule` | yes |
| dedupe-svc-059 | `WORKER_COUNT` | yes |
| dedupe-svc-059 | `docs/architecture.md#core-layer` | yes |
| dedupe-svc-059 | `django` | yes |
| dedupe-svc-059 | `idna` | yes |
| dedupe-svc-059 | `migrate` | yes |
| dedupe-svc-059 | `port` | yes |
| dedupe-svc-059 | `src/dedupe/legacy.py` | yes |
| dedupe-svc-091 | `docs/architecture.md` | yes |
| dedupe-svc-091 | `emit` | yes |
| dedupe-svc-091 | `API_TOKEN` | yes |
| dedupe-svc-091 | `docs/architecture.md#core-layer` | yes |
| dedupe-svc-091 | `redis` | yes |
| dedupe-svc-091 | `lxml` | yes |
| dedupe-svc-091 | `smoke` | yes |
| dedupe-svc-091 | `port` | yes |
| dedupe-svc-091 | `src/dedupe/legacy.py` | yes |
| feeds-svc-022 | `docs/architecture.md` | yes |
| feeds-svc-022 | `dispatch` | yes |
| feeds-svc-022 | `MAX_RETRIES` | yes |
| feeds-svc-022 | `docs/architecture.md#core-layer` | yes |
| feeds-svc-022 | `flask` | yes |
| feeds-svc-022 | `structlog` | yes |
| feeds-svc-022 | `deploy` | yes |
| feeds-svc-022 | `port` | yes |
| feeds-svc-022 | `src/feeds/legacy.py` | yes |
| feeds-svc-054 | `docs/architecture.md` | yes |
| feeds-svc-054 | `publish` | yes |
| feeds-svc-054 | `CACHE_TTL` | yes |
| feeds-svc-054 | `docs/architecture.md#core-layer` | yes |
| feeds-svc-054 | `tornado` | yes |
| feeds-svc-054 | `cytoolz` | yes |
| feeds-svc-054 | `package` | yes |
| feeds-svc-054 | `port` | yes |
| feeds-svc-054 | `src/feeds/legacy.py` | yes |
| feeds-svc-086 | `docs/architecture.md` | yes |
| feeds-svc-086 | `fetch` | yes |
| feeds-svc-086 | `REGION_NAME` | yes |
| feeds-svc-086 | `docs/architecture.md#core-layer` | yes |
| feeds-svc-086 | `pillow` | yes |
| feeds-svc-086 | `msgpack` | yes |
| feeds-svc-086 | `bench` | yes |
| feeds-svc-086 | `port` | yes |
| feeds-svc-086 | `src/feeds/legacy.py` | yes |
| forecast-svc-026 | `docs/architecture.md` | yes |
| forecast-svc-026 | `scan` | yes |
| forecast-svc-026 | `LOG_PATH` | yes |
| forecast-svc-026 | `docs/architecture.md#core-layer` | yes |
| forecast-svc-026 | `starlette` | no |
| forecast-svc-026 | `msgpack` | yes |
| forecast-svc-026 | `bench` | yes |
| forecast-svc-026 | `port` | yes |
| forecast-svc-026 | `src/forecast/legacy.py` | yes |
| forecast-svc-058 | `docs/architecture.md` | yes |
| forecast-svc-058 | `persist` | yes |
| forecast-svc-058 | `MAX_RETRIES` | yes |
| forecast-svc-058 | `docs/architecture.md#core-layer` | yes |
| forecast-svc-058 | `werkzeug` | yes |
| forecast-svc-058 | `arrow` | yes |
| forecast-svc-058 | `deploy` | yes |
| forecast-svc-058 | `port` | yes |
| forecast-svc-058 | `src/forecast/legacy.py` | yes |
| forecast-svc-090 | `docs/architecture.md` | yes |
| forecast-svc-090 | `compute` | yes |
| forecast-svc-090 | `CACHE_TTL` | yes |
| forecast-svc-090 | `docs/architecture.md#core-layer` | yes |
| forecast-svc-090 | `numpy` | yes |
| forecast-svc-090 | `pyyaml` | yes |
| forecast-svc-090 | `package` | yes |
| forecast-svc-090 | `port` | yes |
| forecast-svc-090 | `src/forecast/legacy.py` | yes |
| gateway-svc-012 | `docs/architecture.md` | yes |
| gateway-svc-012 | `publish` | yes |
| gateway-svc-012 | `BATCH_LIMIT` | yes |
| gateway-svc-012 | `docs/architecture.md#core-layer` | yes |
| gateway-svc-012 | `pytest` | yes |
| gateway-svc-012 | `multidict` | yes |
| gateway-svc-012 | `image` | yes |
| gateway-svc-012 | `port` | yes |
| gateway-svc-012 | `src/gateway/legacy.py` | yes |
| gateway-svc-044 | `docs/architecture.md` | yes |
| gateway-svc-044 | `fetch` | yes |
| gateway-svc-044 | `LOG_PATH` | yes |
| gateway-svc-044 | `docs/architecture.md#core-layer` | yes |
| gateway-svc-044 | `flask` | yes |
| gateway-svc-044 | `chardet` | yes |
| gateway-svc-044 | `publish` | yes |
| gateway-svc-044 | `port` | yes |
| gateway-svc-044 | `src/gateway/legacy.py` | yes |
| gateway-svc-076 | `docs/architecture.md` | yes |
| gateway-svc-076 | `unpack` | yes |
| gateway-svc-076 | `MAX_RETRIES` | yes |
| gateway-svc-076 | `docs/architecture.md#core-layer` | yes |
| gateway-svc-076 | `tornado` | yes |
| gateway-svc-076 | `pyparsing` | yes |
| gateway-svc-076 | `seed` | yes |
| gateway-svc-076 | `port` | yes |
| gateway-svc-076 | `src/gateway/legacy.py` | yes |
| identity-svc-019 | `docs/architecture.md` | yes |
| identity-svc-019 | `merge` | yes |
| identity-svc-019 | `API_TOKEN` | yes |
| identity-svc-019 | `docs/architecture.md#core-layer` | yes |
| identity-svc-019 | `aiohttp` | yes |
| identity-svc-019 | `sortedcontainers` | yes |
| identity-svc-019 | `smoke` | yes |
| identity-svc-019 | `port` | yes |
| identity-svc-019 | `src/identity/legacy.py` | yes |
| identity-svc-051 | `docs/architecture.md` | yes |
| identity-svc-051 | `prune` | yes |
| identity-svc-051 | `QUEUE_SIZE` | yes |
| identity-svc-051 | `docs/architecture.md#core-layer` | yes |
| identity-svc-051 | `alembic` | yes |
| identity-svc-051 | `anyio` | yes |
| identity-svc-051 | `bundle` | yes |
| identity-svc-051 | `port` | yes |
| identity-svc-051 | `src/identity/legacy.py` | yes |
| identity-svc-083 | `docs/architecture.md` | yes |
| identity-svc-083 | `collect` | yes |
| identity-svc-083 | `DB_TIMEOUT` | yes |
| identity-svc-083 | `docs/architecture.md#core-layer` | yes |
| identity-svc-083 | `pandas` | yes |
| identity-svc-083 | `packaging` | no |
| identity-svc-083 | `migrate` | yes |
| identity-svc-083 | `port` | yes |
| identity-svc-083 | `src/identity/legacy.py` | yes |
| ingest-svc-005 | `docs/architecture.md` | yes |
| ingest-svc-005 | `scan` | yes |
| ingest-svc-005 | `WORKER_COUNT` | yes |
| ingest-svc-005 | `docs/architecture.md#core-layer` | yes |
| ingest-svc-005 | `scrapy` | yes |
| ingest-svc-005 | `tenacity` | yes |
| ingest-svc-005 | `release` | yes |
| ingest-svc-005 | `port` | yes |
| ingest-svc-005 | `src/ingest/legacy.py` | yes |
| ingest-svc-037 | `docs/architecture.md` | yes |
| ingest-svc-037 | `persist` | yes |
| ingest-svc-037 | `API_TOKEN` | yes |
| ingest-svc-037 | `docs/architecture.md#core-layer` | yes |
| ingest-svc-037 | `django` | yes |
| ingest-svc-037 | `wrapt` | yes |
| ingest-svc-037 | `docs` | yes |
| ingest-svc-037 | `port` | yes |
| ingest-svc-037 | `src/ingest/legacy.py` | yes |
| ingest-svc-069 | `docs/architecture.md` | yes |
| ingest-svc-069 | `compute` | yes |
| ingest-svc-069 | `QUEUE_SIZE` | yes |
| ingest-svc-069 | `docs/architecture.md#core-layer` | yes |
| ingest-svc-069 | `redis` | yes |
| ingest-svc-069 | `cachetools` | yes |
| ingest-svc-069 | `lint` | yes |
| ingest-svc-069 | `port` | yes |
| ingest-svc-069 | `src/ingest/legacy.py` | yes |
| inventory-svc-016 | `docs/architecture.md` | yes |
| inventory-svc-016 | `persist` | yes |
| inventory-svc-016 | `IDLE_TIMEOUT` | yes |
| inventory-svc-016 | `docs/architecture.md#core-layer` | yes |
| inventory-svc-016 | `httpx` | no |
| inventory-svc-016 | `pyparsing` | yes |
| inventory-svc-016 | `seed` | yes |
| inventory-svc-016 | `port` | yes |
| inventory-svc-016 | `src/inventory/legacy.py` | yes |
| inventory-svc-048 | `docs/architecture.md` | yes |
| inventory-svc-048 | `compute` | yes |
| inventory-svc-048 | `BATCH_LIMIT` | yes |
| inventory-svc-048 | `docs/architecture.md#core-layer` | yes |
| inventory-svc-048 | `starlette` | no |
| inventory-svc-048 | `ujson` | yes |
| inventory-svc-048 | `image` | yes |
| inventory-svc-048 | `port` | yes |
| inventory-svc-048 | `src/inventory/legacy.py` | yes |
| inventory-svc-080 | `docs/architecture.md` | yes |
| inventory-svc-080 | `schedule` | yes |
| inventory-svc-080 | `LOG_PATH` | yes |
| inventory-svc-080 | `docs/architecture.md#core-layer` | yes |
| inventory-svc-080 | `werkzeug` | yes |
| inventory-svc-080 | `zstandard` | yes |
| inventory-svc-080 | `publish` | yes |
| inventory-svc-080 | `port` | yes |
| inventory-svc-080 | `src/inventory/legacy.py` | yes |
| mailer-svc-003 | `docs/architecture.md` | yes |
| mailer-svc-003 | `normalise` | yes |
| mailer-svc-003 | `BACKOFF_BASE` | yes |
| mailer-svc-003 | `docs/architecture.md#core-layer` | yes |
| mailer-svc-003 | `redis` | yes |
| mailer-svc-003 | `brotli` | yes |
| mailer-svc-003 | `bundle` | yes |
| mailer-svc-003 | `port` | yes |
| mailer-svc-003 | `src/mailer/legacy.py` | yes |
| mailer-svc-035 | `docs/architecture.md` | yes |
| mailer-svc-035 | `validate` | yes |
| mailer-svc-035 | `LOCK_TTL` | yes |
| mailer-svc-035 | `docs/architecture.md#core-layer` | yes |
| mailer-svc-035 | `marshmallow` | yes |
| mailer-svc-035 | `tenacity` | yes |
| mailer-svc-035 | `migrate` | yes |
| mailer-svc-035 | `port` | yes |
| mailer-svc-035 | `src/mailer/legacy.py` | yes |
| mailer-svc-067 | `docs/architecture.md` | yes |
| mailer-svc-067 | `submit` | yes |
| mailer-svc-067 | `TRACE_LEVEL` | yes |
| mailer-svc-067 | `docs/architecture.md#core-layer` | yes |
| mailer-svc-067 | `sqlalchemy` | yes |
| mailer-svc-067 | `wrapt` | yes |
| mailer-svc-067 | `smoke` | yes |
| mailer-svc-067 | `port` | yes |
| mailer-svc-067 | `src/mailer/legacy.py` | yes |
| mailer-svc-099 | `docs/architecture.md` | yes |
| mailer-svc-099 | `register` | no |
| mailer-svc-099 | `SHARD_KEY` | yes |
| mailer-svc-099 | `docs/architecture.md#core-layer` | yes |
| mailer-svc-099 | `jinja2` | yes |
| mailer-svc-099 | `cachetools` | yes |
| mailer-svc-099 | `bundle` | yes |
| mailer-svc-099 | `port` | yes |
| mailer-svc-099 | `src/mailer/legacy.py` | yes |
| metrics-svc-009 | `docs/architecture.md` | yes |
| metrics-svc-009 | `prune` | yes |
| metrics-svc-009 | `SHARD_KEY` | yes |
| metrics-svc-009 | `docs/architecture.md#core-layer` | yes |
| metrics-svc-009 | `celery` | yes |
| metrics-svc-009 | `cachetools` | yes |
| metrics-svc-009 | `lint` | yes |
| metrics-svc-009 | `port` | yes |
| metrics-svc-009 | `src/metrics/legacy.py` | yes |
| metrics-svc-041 | `docs/architecture.md` | yes |
| metrics-svc-041 | `collect` | yes |
| metrics-svc-041 | `WORKER_COUNT` | yes |
| metrics-svc-041 | `docs/architecture.md#core-layer` | yes |
| metrics-svc-041 | `aiohttp` | yes |
| metrics-svc-041 | `toolz` | yes |
| metrics-svc-041 | `release` | yes |
| metrics-svc-041 | `port` | yes |
| metrics-svc-041 | `src/metrics/legacy.py` | yes |
| metrics-svc-073 | `docs/architecture.md` | yes |
| metrics-svc-073 | `resolve` | yes |
| metrics-svc-073 | `API_TOKEN` | yes |
| metrics-svc-073 | `docs/architecture.md#core-layer` | yes |
| metrics-svc-073 | `alembic` | yes |
| metrics-svc-073 | `orjson` | yes |
| metrics-svc-073 | `docs` | yes |
| metrics-svc-073 | `port` | yes |
| metrics-svc-073 | `src/metrics/legacy.py` | yes |
| notify-svc-008 | `docs/architecture.md` | yes |
| notify-svc-008 | `render` | yes |
| notify-svc-008 | `LOG_PATH` | yes |
| notify-svc-008 | `docs/architecture.md#core-layer` | yes |
| notify-svc-008 | `pydantic` | yes |
| notify-svc-008 | `frozenlist` | yes |
| notify-svc-008 | `publish` | yes |
| notify-svc-008 | `port` | yes |
| notify-svc-008 | `src/notify/legacy.py` | yes |
| notify-svc-040 | `docs/architecture.md` | yes |
| notify-svc-040 | `merge` | yes |
| notify-svc-040 | `MAX_RETRIES` | yes |
| notify-svc-040 | `docs/architecture.md#core-layer` | yes |
| notify-svc-040 | `boto3` | no |
| notify-svc-040 | `colorama` | yes |
| notify-svc-040 | `seed` | yes |
| notify-svc-040 | `port` | yes |
| notify-svc-040 | `src/notify/legacy.py` | yes |
| notify-svc-072 | `docs/architecture.md` | yes |
| notify-svc-072 | `prune` | yes |
| notify-svc-072 | `CACHE_TTL` | yes |
| notify-svc-072 | `docs/architecture.md#core-layer` | yes |
| notify-svc-072 | `attrs` | yes |
| notify-svc-072 | `multidict` | yes |
| notify-svc-072 | `image` | yes |
| notify-svc-072 | `port` | yes |
| notify-svc-072 | `src/notify/legacy.py` | yes |
| payments-svc-007 | `docs/architecture.md` | yes |
| payments-svc-007 | `emit` | yes |
| payments-svc-007 | `CIPHER_MODE` | yes |
| payments-svc-007 | `docs/architecture.md#core-layer` | yes |
| payments-svc-007 | `alembic` | yes |
| payments-svc-007 | `wrapt` | yes |
| payments-svc-007 | `smoke` | yes |
| payments-svc-007 | `port` | yes |
| payments-svc-007 | `src/payments/legacy.py` | yes |
| payments-svc-039 | `docs/architecture.md` | yes |
| payments-svc-039 | `expand` | yes |
| payments-svc-039 | `BACKOFF_BASE` | yes |
| payments-svc-039 | `docs/architecture.md#core-layer` | yes |
| payments-svc-039 | `pandas` | yes |
| payments-svc-039 | `cachetools` | yes |
| payments-svc-039 | `bundle` | yes |
| payments-svc-039 | `port` | yes |
| payments-svc-039 | `src/payments/legacy.py` | yes |
| payments-svc-071 | `docs/architecture.md` | yes |
| payments-svc-071 | `render` | yes |
| payments-svc-071 | `LOCK_TTL` | yes |
| payments-svc-071 | `docs/architecture.md#core-layer` | yes |
| payments-svc-071 | `scrapy` | yes |
| payments-svc-071 | `toolz` | yes |
| payments-svc-071 | `migrate` | yes |
| payments-svc-071 | `port` | yes |
| payments-svc-071 | `src/payments/legacy.py` | yes |
| pricing-svc-018 | `docs/architecture.md` | yes |
| pricing-svc-018 | `expand` | yes |
| pricing-svc-018 | `CACHE_TTL` | yes |
| pricing-svc-018 | `docs/architecture.md#core-layer` | yes |
| pricing-svc-018 | `boto3` | no |
| pricing-svc-018 | `ujson` | yes |
| pricing-svc-018 | `package` | yes |
| pricing-svc-018 | `port` | yes |
| pricing-svc-018 | `src/pricing/legacy.py` | yes |
| pricing-svc-050 | `docs/architecture.md` | yes |
| pricing-svc-050 | `render` | yes |
| pricing-svc-050 | `REGION_NAME` | yes |
| pricing-svc-050 | `docs/architecture.md#core-layer` | yes |
| pricing-svc-050 | `attrs` | yes |
| pricing-svc-050 | `zstandard` | yes |
| pricing-svc-050 | `bench` | yes |
| pricing-svc-050 | `port` | yes |
| pricing-svc-050 | `src/pricing/legacy.py` | yes |
| pricing-svc-082 | `docs/architecture.md` | yes |
| pricing-svc-082 | `merge` | yes |
| pricing-svc-082 | `PAGE_SIZE` | yes |
| pricing-svc-082 | `docs/architecture.md#core-layer` | yes |
| pricing-svc-082 | `httpx` | no |
| pricing-svc-082 | `structlog` | yes |
| pricing-svc-082 | `deploy` | yes |
| pricing-svc-082 | `port` | yes |
| pricing-svc-082 | `src/pricing/legacy.py` | yes |
| profile-svc-014 | `docs/architecture.md` | yes |
| profile-svc-014 | `validate` | yes |
| profile-svc-014 | `REGION_NAME` | yes |
| profile-svc-014 | `docs/architecture.md#core-layer` | yes |
| profile-svc-014 | `werkzeug` | yes |
| profile-svc-014 | `chardet` | yes |
| profile-svc-014 | `bench` | yes |
| profile-svc-014 | `port` | yes |
| profile-svc-014 | `src/profile/legacy.py` | yes |
| profile-svc-046 | `docs/architecture.md` | yes |
| profile-svc-046 | `submit` | yes |
| profile-svc-046 | `PAGE_SIZE` | yes |
| profile-svc-046 | `docs/architecture.md#core-layer` | yes |
| profile-svc-046 | `numpy` | yes |
| profile-svc-046 | `pyparsing` | yes |
| profile-svc-046 | `deploy` | yes |
| profile-svc-046 | `port` | yes |
| profile-svc-046 | `src/profile/legacy.py` | yes |
| profile-svc-078 | `docs/architecture.md` | yes |
| profile-svc-078 | `register` | no |
| profile-svc-078 | `UPLOAD_ROOT` | yes |
| profile-svc-078 | `docs/architecture.md#core-layer` | yes |
| profile-svc-078 | `pytest` | yes |
| profile-svc-078 | `ujson` | yes |
| profile-svc-078 | `package` | yes |
| profile-svc-078 | `port` | yes |
| profile-svc-078 | `src/profile/legacy.py` | yes |
| reports-svc-004 | `docs/architecture.md` | yes |
| reports-svc-004 | `submit` | yes |
| reports-svc-004 | `MAX_RETRIES` | yes |
| reports-svc-004 | `docs/architecture.md#core-layer` | yes |
| reports-svc-004 | `starlette` | no |
| reports-svc-004 | `sniffio` | yes |
| reports-svc-004 | `seed` | yes |
| reports-svc-004 | `port` | yes |
| reports-svc-004 | `src/reports/legacy.py` | yes |
| reports-svc-036 | `docs/architecture.md` | yes |
| reports-svc-036 | `register` | no |
| reports-svc-036 | `CACHE_TTL` | yes |
| reports-svc-036 | `docs/architecture.md#core-layer` | yes |
| reports-svc-036 | `werkzeug` | yes |
| reports-svc-036 | `filelock` | yes |
| reports-svc-036 | `image` | yes |
| reports-svc-036 | `port` | yes |
| reports-svc-036 | `src/reports/legacy.py` | yes |
| reports-svc-068 | `docs/architecture.md` | yes |
| reports-svc-068 | `scan` | yes |
| reports-svc-068 | `REGION_NAME` | yes |
| reports-svc-068 | `docs/architecture.md#core-layer` | yes |
| reports-svc-068 | `numpy` | yes |
| reports-svc-068 | `frozenlist` | yes |
| reports-svc-068 | `publish` | yes |
| reports-svc-068 | `port` | yes |
| reports-svc-068 | `src/reports/legacy.py` | yes |
| roster-svc-025 | `docs/architecture.md` | yes |
| roster-svc-025 | `submit` | yes |
| roster-svc-025 | `CIPHER_MODE` | yes |
| roster-svc-025 | `docs/architecture.md#core-layer` | yes |
| roster-svc-025 | `redis` | yes |
| roster-svc-025 | `yarl` | yes |
| roster-svc-025 | `docs` | yes |
| roster-svc-025 | `port` | yes |
| roster-svc-025 | `src/roster/legacy.py` | yes |
| roster-svc-057 | `docs/architecture.md` | yes |
| roster-svc-057 | `register` | no |
| roster-svc-057 | `BACKOFF_BASE` | yes |
| roster-svc-057 | `docs/architecture.md#core-layer` | yes |
| roster-svc-057 | `marshmallow` | yes |
| roster-svc-057 | `certifi` | yes |
| roster-svc-057 | `lint` | yes |
| roster-svc-057 | `port` | yes |
| roster-svc-057 | `src/roster/legacy.py` | yes |
| roster-svc-089 | `docs/architecture.md` | yes |
| roster-svc-089 | `scan` | yes |
| roster-svc-089 | `LOCK_TTL` | yes |
| roster-svc-089 | `docs/architecture.md#core-layer` | yes |
| roster-svc-089 | `sqlalchemy` | yes |
| roster-svc-089 | `idna` | yes |
| roster-svc-089 | `release` | yes |
| roster-svc-089 | `port` | yes |
| roster-svc-089 | `src/roster/legacy.py` | yes |
| scheduler-svc-010 | `docs/architecture.md` | yes |
| scheduler-svc-010 | `resolve` | yes |
| scheduler-svc-010 | `PAGE_SIZE` | yes |
| scheduler-svc-010 | `docs/architecture.md#core-layer` | yes |
| scheduler-svc-010 | `tornado` | yes |
| scheduler-svc-010 | `colorama` | yes |
| scheduler-svc-010 | `deploy` | yes |
| scheduler-svc-010 | `port` | yes |
| scheduler-svc-010 | `src/scheduler/legacy.py` | yes |
| scheduler-svc-042 | `docs/architecture.md` | yes |
| scheduler-svc-042 | `login` | yes |
| scheduler-svc-042 | `UPLOAD_ROOT` | yes |
| scheduler-svc-042 | `docs/architecture.md#core-layer` | yes |
| scheduler-svc-042 | `pillow` | yes |
| scheduler-svc-042 | `multidict` | yes |
| scheduler-svc-042 | `package` | yes |
| scheduler-svc-042 | `port` | yes |
| scheduler-svc-042 | `src/scheduler/legacy.py` | yes |
| scheduler-svc-074 | `docs/architecture.md` | yes |
| scheduler-svc-074 | `attach` | yes |
| scheduler-svc-074 | `FLUSH_EVERY` | yes |
| scheduler-svc-074 | `docs/architecture.md#core-layer` | yes |
| scheduler-svc-074 | `pydantic` | yes |
| scheduler-svc-074 | `chardet` | yes |
| scheduler-svc-074 | `bench` | yes |
| scheduler-svc-074 | `port` | yes |
| scheduler-svc-074 | `src/scheduler/legacy.py` | yes |
| search-svc-001 | `docs/architecture.md` | yes |
| search-svc-001 | `dispatch` | yes |
| search-svc-001 | `API_TOKEN` | yes |
| search-svc-001 | `docs/architecture.md#core-layer` | yes |
| search-svc-001 | `sqlalchemy` | yes |
| search-svc-001 | `lxml` | yes |
| search-svc-001 | `docs` | yes |
| search-svc-001 | `port` | yes |
| search-svc-001 | `src/search/legacy.py` | yes |
| search-svc-033 | `docs/architecture.md` | yes |
| search-svc-033 | `publish` | yes |
| search-svc-033 | `QUEUE_SIZE` | yes |
| search-svc-033 | `docs/architecture.md#core-layer` | yes |
| search-svc-033 | `jinja2` | yes |
| search-svc-033 | `brotli` | yes |
| search-svc-033 | `lint` | yes |
| search-svc-033 | `port` | yes |
| search-svc-033 | `src/search/legacy.py` | yes |
| search-svc-065 | `docs/architecture.md` | yes |
| search-svc-065 | `fetch` | yes |
| search-svc-065 | `DB_TIMEOUT` | yes |
| search-svc-065 | `docs/architecture.md#core-layer` | yes |
| search-svc-065 | `click` | no |
| search-svc-065 | `tenacity` | no |
| search-svc-065 | `release` | yes |
| search-svc-065 | `port` | yes |
| search-svc-065 | `src/search/legacy.py` | yes |
| search-svc-097 | `docs/architecture.md` | yes |
| search-svc-097 | `unpack` | yes |
| search-svc-097 | `CIPHER_MODE` | yes |
| search-svc-097 | `docs/architecture.md#core-layer` | yes |
| search-svc-097 | `celery` | yes |
| search-svc-097 | `wrapt` | yes |
| search-svc-097 | `docs` | yes |
| search-svc-097 | `port` | yes |
| search-svc-097 | `src/search/legacy.py` | yes |
| session-svc-031 | `docs/architecture.md` | yes |
| session-svc-031 | `resolve` | yes |
| session-svc-031 | `TRACE_LEVEL` | yes |
| session-svc-031 | `docs/architecture.md#core-layer` | yes |
| session-svc-031 | `celery` | yes |
| session-svc-031 | `lxml` | yes |
| session-svc-031 | `smoke` | yes |
| session-svc-031 | `port` | yes |
| session-svc-031 | `src/session/legacy.py` | yes |
| session-svc-063 | `docs/architecture.md` | yes |
| session-svc-063 | `login` | yes |
| session-svc-063 | `SHARD_KEY` | yes |
| session-svc-063 | `docs/architecture.md#core-layer` | yes |
| session-svc-063 | `aiohttp` | yes |
| session-svc-063 | `brotli` | yes |
| session-svc-063 | `bundle` | yes |
| session-svc-063 | `port` | yes |
| session-svc-063 | `src/session/legacy.py` | yes |
| session-svc-095 | `docs/architecture.md` | yes |
| session-svc-095 | `attach` | yes |
| session-svc-095 | `WORKER_COUNT` | yes |
| session-svc-095 | `docs/architecture.md#core-layer` | yes |
| session-svc-095 | `alembic` | yes |
| session-svc-095 | `tenacity` | yes |
| session-svc-095 | `migrate` | yes |
| session-svc-095 | `port` | yes |
| session-svc-095 | `src/session/legacy.py` | yes |
| shipping-svc-017 | `docs/architecture.md` | yes |
| shipping-svc-017 | `schedule` | yes |
| shipping-svc-017 | `LOCK_TTL` | yes |
| shipping-svc-017 | `docs/architecture.md#core-layer` | yes |
| shipping-svc-017 | `pandas` | yes |
| shipping-svc-017 | `h11` | yes |
| shipping-svc-017 | `release` | yes |
| shipping-svc-017 | `port` | yes |
| shipping-svc-017 | `src/shipping/legacy.py` | yes |
| shipping-svc-049 | `docs/architecture.md` | yes |
| shipping-svc-049 | `emit` | yes |
| shipping-svc-049 | `TRACE_LEVEL` | yes |
| shipping-svc-049 | `docs/architecture.md#core-layer` | yes |
| shipping-svc-049 | `scrapy` | yes |
| shipping-svc-049 | `sortedcontainers` | yes |
| shipping-svc-049 | `docs` | yes |
| shipping-svc-049 | `port` | yes |
| shipping-svc-049 | `src/shipping/legacy.py` | yes |
| shipping-svc-081 | `docs/architecture.md` | yes |
| shipping-svc-081 | `expand` | yes |
| shipping-svc-081 | `SHARD_KEY` | yes |
| shipping-svc-081 | `docs/architecture.md#core-layer` | yes |
| shipping-svc-081 | `django` | yes |
| shipping-svc-081 | `anyio` | yes |
| shipping-svc-081 | `lint` | yes |
| shipping-svc-081 | `port` | yes |
| shipping-svc-081 | `src/shipping/legacy.py` | yes |
| storage-svc-011 | `docs/architecture.md` | yes |
| storage-svc-011 | `attach` | yes |
| storage-svc-011 | `DB_TIMEOUT` | yes |
| storage-svc-011 | `docs/architecture.md#core-layer` | yes |
| storage-svc-011 | `jinja2` | yes |
| storage-svc-011 | `toolz` | yes |
| storage-svc-011 | `migrate` | yes |
| storage-svc-011 | `port` | yes |
| storage-svc-011 | `src/storage/legacy.py` | yes |
| storage-svc-043 | `docs/architecture.md` | yes |
| storage-svc-043 | `dispatch` | yes |
| storage-svc-043 | `CIPHER_MODE` | yes |
| storage-svc-043 | `docs/architecture.md#core-layer` | yes |
| storage-svc-043 | `click` | no |
| storage-svc-043 | `orjson` | no |
| storage-svc-043 | `smoke` | yes |
| storage-svc-043 | `port` | yes |
| storage-svc-043 | `src/storage/legacy.py` | yes |
| storage-svc-075 | `docs/architecture.md` | yes |
| storage-svc-075 | `publish` | yes |
| storage-svc-075 | `BACKOFF_BASE` | yes |
| storage-svc-075 | `docs/architecture.md#core-layer` | yes |
| storage-svc-075 | `celery` | yes |
| storage-svc-075 | `pendulum` | yes |
| storage-svc-075 | `bundle` | yes |
| storage-svc-075 | `port` | yes |
| storage-svc-075 | `src/storage/legacy.py` | yes |
| tagging-svc-023 | `docs/architecture.md` | yes |
| tagging-svc-023 | `fetch` | yes |
| tagging-svc-023 | `WORKER_COUNT` | yes |
| tagging-svc-023 | `docs/architecture.md#core-layer` | yes |
| tagging-svc-023 | `sqlalchemy` | yes |
| tagging-svc-023 | `packaging` | no |
| tagging-svc-023 | `migrate` | yes |
| tagging-svc-023 | `port` | yes |
| tagging-svc-023 | `src/tagging/legacy.py` | yes |
| tagging-svc-055 | `docs/architecture.md` | yes |
| tagging-svc-055 | `unpack` | yes |
| tagging-svc-055 | `API_TOKEN` | yes |
| tagging-svc-055 | `docs/architecture.md#core-layer` | yes |
| tagging-svc-055 | `jinja2` | yes |
| tagging-svc-055 | `yarl` | yes |
| tagging-svc-055 | `smoke` | yes |
| tagging-svc-055 | `port` | yes |
| tagging-svc-055 | `src/tagging/legacy.py` | yes |
| tagging-svc-087 | `docs/architecture.md` | yes |
| tagging-svc-087 | `normalise` | yes |
| tagging-svc-087 | `QUEUE_SIZE` | yes |
| tagging-svc-087 | `docs/architecture.md#core-layer` | yes |
| tagging-svc-087 | `click` | no |
| tagging-svc-087 | `certifi` | no |
| tagging-svc-087 | `bundle` | yes |
| tagging-svc-087 | `port` | yes |
| tagging-svc-087 | `src/tagging/legacy.py` | yes |
| telemetry-svc-020 | `docs/architecture.md` | yes |
| telemetry-svc-020 | `collect` | yes |
| telemetry-svc-020 | `FLUSH_EVERY` | yes |
| telemetry-svc-020 | `docs/architecture.md#core-layer` | yes |
| telemetry-svc-020 | `pillow` | yes |
| telemetry-svc-020 | `zstandard` | yes |
| telemetry-svc-020 | `publish` | yes |
| telemetry-svc-020 | `port` | yes |
| telemetry-svc-020 | `src/telemetry/legacy.py` | yes |
| telemetry-svc-052 | `docs/architecture.md` | yes |
| telemetry-svc-052 | `resolve` | yes |
| telemetry-svc-052 | `IDLE_TIMEOUT` | yes |
| telemetry-svc-052 | `docs/architecture.md#core-layer` | yes |
| telemetry-svc-052 | `pydantic` | yes |
| telemetry-svc-052 | `structlog` | yes |
| telemetry-svc-052 | `seed` | yes |
| telemetry-svc-052 | `port` | yes |
| telemetry-svc-052 | `src/telemetry/legacy.py` | yes |
| telemetry-svc-084 | `docs/architecture.md` | yes |
| telemetry-svc-084 | `login` | yes |
| telemetry-svc-084 | `BATCH_LIMIT` | yes |
| telemetry-svc-084 | `docs/architecture.md#core-layer` | yes |
| telemetry-svc-084 | `boto3` | no |
| telemetry-svc-084 | `cytoolz` | yes |
| telemetry-svc-084 | `image` | yes |
| telemetry-svc-084 | `port` | yes |
| telemetry-svc-084 | `src/telemetry/legacy.py` | yes |
| throttle-svc-029 | `docs/architecture.md` | yes |
| throttle-svc-029 | `render` | yes |
| throttle-svc-029 | `DB_TIMEOUT` | yes |
| throttle-svc-029 | `docs/architecture.md#core-layer` | yes |
| throttle-svc-029 | `alembic` | yes |
| throttle-svc-029 | `idna` | yes |
| throttle-svc-029 | `release` | yes |
| throttle-svc-029 | `port` | yes |
| throttle-svc-029 | `src/throttle/legacy.py` | yes |
| throttle-svc-061 | `docs/architecture.md` | yes |
| throttle-svc-061 | `merge` | yes |
| throttle-svc-061 | `CIPHER_MODE` | yes |
| throttle-svc-061 | `docs/architecture.md#core-layer` | yes |
| throttle-svc-061 | `pandas` | yes |
| throttle-svc-061 | `lxml` | yes |
| throttle-svc-061 | `docs` | yes |
| throttle-svc-061 | `port` | yes |
| throttle-svc-061 | `src/throttle/legacy.py` | yes |
| throttle-svc-093 | `docs/architecture.md` | yes |
| throttle-svc-093 | `prune` | yes |
| throttle-svc-093 | `BACKOFF_BASE` | yes |
| throttle-svc-093 | `docs/architecture.md#core-layer` | yes |
| throttle-svc-093 | `scrapy` | yes |
| throttle-svc-093 | `brotli` | yes |
| throttle-svc-093 | `lint` | yes |
| throttle-svc-093 | `port` | yes |
| throttle-svc-093 | `src/throttle/legacy.py` | yes |
| translate-svc-028 | `docs/architecture.md` | yes |
| translate-svc-028 | `emit` | yes |
| translate-svc-028 | `PAGE_SIZE` | yes |
| translate-svc-028 | `docs/architecture.md#core-layer` | yes |
| translate-svc-028 | `attrs` | yes |
| translate-svc-028 | `arrow` | yes |
| translate-svc-028 | `seed` | yes |
| translate-svc-028 | `port` | yes |
| translate-svc-028 | `src/translate/legacy.py` | yes |
| translate-svc-060 | `docs/architecture.md` | yes |
| translate-svc-060 | `expand` | yes |
| translate-svc-060 | `UPLOAD_ROOT` | yes |
| translate-svc-060 | `docs/architecture.md#core-layer` | yes |
| translate-svc-060 | `httpx` | no |
| translate-svc-060 | `pyyaml` | yes |
| translate-svc-060 | `image` | yes |
| translate-svc-060 | `port` | yes |
| translate-svc-060 | `src/translate/legacy.py` | yes |
| translate-svc-092 | `docs/architecture.md` | yes |
| translate-svc-092 | `render` | yes |
| translate-svc-092 | `FLUSH_EVERY` | yes |
| translate-svc-092 | `docs/architecture.md#core-layer` | yes |
| translate-svc-092 | `starlette` | no |
| translate-svc-092 | `humanize` | yes |
| translate-svc-092 | `publish` | yes |
| translate-svc-092 | `port` | yes |
| translate-svc-092 | `src/translate/legacy.py` | yes |
| webhook-svc-030 | `docs/architecture.md` | yes |
| webhook-svc-030 | `prune` | yes |
| webhook-svc-030 | `BATCH_LIMIT` | yes |
| webhook-svc-030 | `docs/architecture.md#core-layer` | yes |
| webhook-svc-030 | `pydantic` | yes |
| webhook-svc-030 | `pyyaml` | yes |
| webhook-svc-030 | `package` | yes |
| webhook-svc-030 | `port` | yes |
| webhook-svc-030 | `src/webhook/legacy.py` | yes |
| webhook-svc-062 | `docs/architecture.md` | yes |
| webhook-svc-062 | `collect` | yes |
| webhook-svc-062 | `LOG_PATH` | yes |
| webhook-svc-062 | `docs/architecture.md#core-layer` | yes |
| webhook-svc-062 | `boto3` | no |
| webhook-svc-062 | `humanize` | yes |
| webhook-svc-062 | `bench` | yes |
| webhook-svc-062 | `port` | yes |
| webhook-svc-062 | `src/webhook/legacy.py` | yes |
| webhook-svc-094 | `docs/architecture.md` | yes |
| webhook-svc-094 | `resolve` | yes |
| webhook-svc-094 | `MAX_RETRIES` | yes |
| webhook-svc-094 | `docs/architecture.md#core-layer` | yes |
| webhook-svc-094 | `attrs` | yes |
| webhook-svc-094 | `sniffio` | yes |
| webhook-svc-094 | `deploy` | yes |
| webhook-svc-094 | `port` | yes |
| webhook-svc-094 | `src/webhook/legacy.py` | yes |
| workflow-svc-015 | `docs/architecture.md` | yes |
| workflow-svc-015 | `register` | no |
| workflow-svc-015 | `QUEUE_SIZE` | yes |
| workflow-svc-015 | `docs/architecture.md#core-layer` | yes |
| workflow-svc-015 | `django` | yes |
| workflow-svc-015 | `pendulum` | yes |
| workflow-svc-015 | `bundle` | yes |
| workflow-svc-015 | `port` | yes |
| workflow-svc-015 | `src/workflow/legacy.py` | yes |
| workflow-svc-047 | `docs/architecture.md` | yes |
| workflow-svc-047 | `scan` | yes |
| workflow-svc-047 | `DB_TIMEOUT` | yes |
| workflow-svc-047 | `docs/architecture.md#core-layer` | yes |
| workflow-svc-047 | `redis` | yes |
| workflow-svc-047 | `h11` | yes |
| workflow-svc-047 | `migrate` | yes |
| workflow-svc-047 | `port` | yes |
| workflow-svc-047 | `src/workflow/legacy.py` | yes |
| workflow-svc-079 | `docs/architecture.md` | yes |
| workflow-svc-079 | `persist` | yes |
| workflow-svc-079 | `CIPHER_MODE` | yes |
| workflow-svc-079 | `docs/architecture.md#core-layer` | yes |
| workflow-svc-079 | `marshmallow` | yes |
| workflow-svc-079 | `sortedcontainers` | yes |
| workflow-svc-079 | `smoke` | yes |
| workflow-svc-079 | `port` | yes |
| workflow-svc-079 | `src/workflow/legacy.py` | yes |
