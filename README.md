# Cross-Team Knowledge Decay Detector

A multi-agent system that detects documentation staleness, code–documentation
drift and expertise concentration as **coupled** signals over a shared
knowledge graph, and converts them into one criticality-ranked remediation
plan.

Status: all six phases implemented and evaluated. The Remediation Agent is
complete — it fuses and ranks findings, drafts fixes as `git apply`-able diffs
where ground truth determines the correct value, routes judgement calls to
worded suggestions, and writes tracker-ready tickets (`--patch`, `--tickets`).

---

## Why

Software organisations encode knowledge in three coupled places: source code,
written documentation, and the memory of the people who built the system. Only
the code is continuously validated. Documentation and human expertise degrade
with no feedback signal.

Existing tooling addresses each channel in isolation — comment-level
inconsistency detectors, README reference checkers, bus-factor calculators —
and each emits an independent, unranked report. Nothing joins them, and nothing
tells a team which finding to fix first.

---

## Install and run

Requires Python 3.9+ (3.12 recommended), `git` on PATH, and `networkx`.

On Python 3.9 and 3.10 also `pip install tomli`; 3.11+ has `tomllib` built in.
Without either, only `pyproject.toml` parsing is skipped - dependency ground
truth still comes from `requirements.txt` and from imports in the code.

```bash
pip install networkx

# build the labelled fixture repository
python tests/make_fixture.py /tmp/fixture_repo

# analyse any repository
python -m kdd analyse /tmp/fixture_repo

# an HTML dashboard you can open in a browser (self-contained, no assets)
python -m kdd analyse /path/to/repo --html report.html
open report.html            # macOS;  xdg-open on Linux

# other output formats
python -m kdd analyse /path/to/repo --markdown report.md --json report.json

# optional LLM mode: LLM claim extraction (rule fallback) + LLM-drafted fixes.
# The default is fully deterministic and offline; LLM mode only activates with a key.
export ANTHROPIC_API_KEY=sk-...
python -m kdd analyse /path/to/repo --llm --html report.html

# export the knowledge graph
python -m kdd graph /path/to/repo --out graph.json

# run the evaluation harness (labelled + unlabelled tiers)
python -m kdd evaluate /tmp/fixture_repo /path/to/repo --out EVALUATION.md

# unit tests
python tests/test_kdd.py

# build and score KDD-Bench-L, the labelled benchmark (about five minutes)
python dataset/build_bench_large.py --repos 100 --controls 12
python dataset/score.py --repos dataset/repos_large \
    --manifest dataset/manifest_large.json --out dataset/RESULTS_LARGE.md

# compare against naive baselines
python dataset/compare_baselines.py --repos dataset/repos_large \
    --out dataset/BASELINES_LARGE.md
```

Useful flags: `--min-score` (relevance floor), `--no-criticality` (ablation),
`--inactivity-days` (how long before a contributor counts as departed).

---

## Architecture

```
SOURCES              DETECTION AGENTS            FUSION              OUTPUT
git history      ->  Docs Staleness Agent   ->                  ->  ranked
README/Markdown      Code Drift Agent           Knowledge Graph      remediation
reST docs            Expertise Risk Agent       code x docs x        plan
AST + config                                    people
                                                + composite
                                                  decay score
```

| Module | Role |
| --- | --- |
| `ingest/repo.py` | git history in one `git log` pass; per-file, per-author commits |
| `ingest/code_parser.py` | AST entity extraction; builds the ground-truth fact base |
| `ingest/doc_parser.py` | Markdown sectioning, reference extraction |
| `ingest/rst_parser.py` | reStructuredText sectioning, role/`` `` `` extraction |
| `ingest/graph.py` | the shared knowledge graph and doc→code linking |
| `claims/extract.py` | typed factual claim extraction with assertion strength |
| `claims/lexicon.py` | English lexicon that separates packages from prose |
| `claims/verify.py` | per-type verification against ground truth |
| `agents/staleness.py` | freshness lag, reference rot, cross-section contradiction |
| `agents/drift.py` | claim verification agent |
| `agents/expertise.py` | bus factor from recency-decayed per-file ownership |
| `scoring.py` | criticality-weighted composite fusion and planning |
| `report.py` / `html_report.py` | Markdown, JSON and self-contained HTML output |

### Composite score

```
score(f) = severity(f) x confidence(f) x weight(signal) x criticality(subject)

criticality = 0.45*centrality + 0.35*churn + 0.20*doc_coupling
```

Criticality is a property of the artifact, computed once from the graph, so
findings on a widely-imported, frequently-changed, heavily-documented module
outrank identical findings on a leaf file.

---

## Design decisions that came out of evaluation

Each of these was forced by auditing real output, not chosen up front.

**Freshness is relative, not absolute.** An old document describing code nobody
has touched is not stale. The signal is the *lag* between a document and the
code it is linked to.

**Assertion strength is recorded at extraction.** `` `login()` `` asserts a
callable exists; a bare backticked token does not. Only strong forms are
eligible to become violations.

**A lexicon separates packages from English.** The dominant false-positive
class was grammar read as a technical claim — "requires authentication",
"needs them", "make arrangements". Requiring backtick markup suppressed these
but collapsed recall from 144 violations to 2 on `requests`, because real
documentation marks up inconsistently. A lexicon check with light morphology
(plurals, gerunds, hyphenated phrases) handles both.

**Absence of evidence is not evidence.** A missing config key is only a
violation when the repository declares configuration explicitly. Without a
manifest the verdict is UNRESOLVED and the claim goes to a review queue.

**Paths resolve relative to the referring document.** Documentation links are
written relative to the doc, or a docs root above it — not the repository root.
Resolving only against the root reported most valid links as broken.

**Changelogs are excluded.** A changelog is supposed to describe the past.
Measuring it for currency produces only noise. `docs/content/2010-news.md`
counts, as does anything under a `news/` or `changelog/` directory.

**Relevance, not detection, is the binding constraint.** Consistent with the
finding that motivates DocPrism (2025): filtering matters more than recall.

---

## Results

Measured on 2026-08-31. Reproduce with the commands above.

### Labelled tier — KDD-Bench-L (112 repositories, 900 seeded defects)

| Signal group | TP | FP | FN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Documentation | 671 | 297 | 129 | 0.693 | 0.839 | 0.759 |
| Expertise | 100 | 0 | 0 | 1.000 | 1.000 | 1.000 |

**False positives across 12 clean control repositories: 0.**

### Baselines

| System | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| B1 — freshness by file timestamp | 0.125 | 0.125 | 0.125 |
| B2 — flag every section | 0.080 | 0.125 | 0.098 |
| **Proposed system** | **0.693** | **0.839** | **0.759** |

### Recall by defect type — where the real findings are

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

D8 detects nothing: the contradiction detector compares sections within a single
file, and the seeded defect spans two. An aggregate F1 of 0.759 conceals an
entire channel producing no output, which is the argument for reporting
per-channel recall.

### Unlabelled tier — real repositories

| Repository | LOC | Doc units | Link coverage | Claims | Resolution | Raw | Surfaced | Suppressed | min/10k LOC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| requests | 12,023 | 157 | 40.1% | 129 | 31.0% | 95 | 47 | 50.5% | 0.007 |
| click | 28,581 | 260 | 65.0% | 438 | 40.4% | 171 | 117 | 31.6% | 0.005 |
| gunicorn | 91,162 | 642 | 82.7% | 634 | 33.9% | 391 | 170 | 56.5% | 0.005 |

Claim violation rates after tuning: 2.5% (requests), 1.7% (click), 19.5%
(gunicorn) — down from 64%, 59% and 76% before the false-positive work.

### Link strategy contribution

| Repository | by path | by symbol | by module | by lexical |
| --- | ---: | ---: | ---: | ---: |
| requests | 0 | 35 | 0 | 41 |
| click | 4 | 145 | 0 | 83 |
| gunicorn | 5 | 95 | 17 | 440 |

---

## Limitations

- Evaluation is on open-source repositories; enterprise documentation differs.
- Precision is measured only on the synthetic fixture, which has an answer key.
  Real-repo precision is assessed by manual audit, not automatically.
- Bus factor uses commit history alone — a weak proxy the literature already
  identifies. Review and discussion data are not yet incorporated.
- Narrative architectural claims cannot be verified and only enter a review
  queue.
- Python only. Tree-sitter would generalise the parser to other languages.
- The criticality ablation does not discriminate on the fixture, which is too
  small; it needs a maintainer-labelled ranking study on real repositories.

## Next

Close the D8 cross-file contradiction gap, widen drafted-fix coverage with
LLM-assisted rewrites for the suggestion cases, wire the generated tickets to
the GitHub/Jira API, add Confluence/Notion ingestion, benchmark against
C4RLLaMA and DocChecker on CoDocBench, and run a maintainer study on whether
ranked plans and drafted patches change re-documentation behaviour.

## Optional LLM mode

The detector is deterministic and needs no LLM. For the optional LLM features (richer claim extraction, drafted-fix rewriting, and the `ask` assistant) a real backend is auto-detected:

- **Claude CLI** — install Claude Code; the `claude` command is used directly (no API key handling).
- **Anthropic** — set `ANTHROPIC_API_KEY`.
- **OpenAI** — set `OPENAI_API_KEY`.
- **Ollama** — run a local server (`ollama serve`); free and offline.

```bash
# chat with your repo, grounded in the real findings
python -m kdd ask /path/to/repo "which docs are most out of date?"

# force a backend / model
KDD_LLM_BACKEND=ollama KDD_OLLAMA_MODEL=llama3 python -m kdd ask /path/to/repo
```

## Enabling the LLM assistant (optional)

The core analysis (`kdd analyse`) is fully offline and needs no model. The
interactive assistant (`kdd ask`) is an optional layer that needs a language-model
backend. Any one of the following enables it:

- **Ollama (free, offline, no API key — recommended):**
  ```
  ollama serve                         # starts the local server on :11434
  ollama pull llama3.2:3b              # ~2 GB model
  export KDD_LLM_BACKEND=ollama
  export KDD_OLLAMA_MODEL=llama3.2:3b  # must match `ollama list` exactly
  python3 -m kdd ask ./dataset/repos/webservice "which docs are most out of date?"
  ```
- **Anthropic:** `export ANTHROPIC_API_KEY=...`
- **OpenAI:** `export OPENAI_API_KEY=...`
- **Claude CLI:** install the `claude` command (zero config).

Check what is detected with `python3 -m kdd ask --backends`. With no backend the
assistant reports that clearly and refuses rather than guessing; it never fabricates
an answer. The findings the assistant cites always come from the deterministic
detector, not from the model.

## Benchmark answer keys

`dataset/KDD_BENCH_answer_key_10k.csv` and `dataset/KDD_BENCH_answer_key_50k.csv`
are flattened answer keys. Both are regenerable from the generator, e.g. for 50k:

    python3 dataset/build_bench_large.py --repos 5000 --controls 500 --seed 17 --out dataset/repos_large
    python3 dataset/make_answer_key_csv.py --manifest dataset/manifest_large.json --out dataset/KDD_BENCH_answer_key_50k.csv
