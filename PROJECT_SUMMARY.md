# Cross-Team Knowledge Decay Detector — Project Summary

**N Thanusha · 22MIS1207 · Review 2**

## The problem

Software organisations store knowledge in three coupled places: source code,
written documentation, and the memory of the people who built the system. Only
the code is continuously validated — it crashes when wrong. Documentation and
human expertise decay silently.

Existing tooling handles each channel in isolation and emits separate, unranked
reports. This work treats decay as one organisational phenomenon.

## What is built

| Phase | Module | Status |
| --- | --- | --- |
| 1 | Ingestion and knowledge graph | Complete |
| 2 | Docs Staleness Agent | Complete |
| 3 | Code Drift Agent | Complete |
| 4 | Expertise Risk Agent | Complete |
| 5 | Remediation Agent | Complete — fusion, ranking, drafted fixes, tickets |
| 6 | Evaluation and datasets | Complete |

All six phases are now implemented, 42 unit tests passing. The core pipeline
requires no API key; an optional LLM mode is available (see below).

### Optional LLM mode

The detector is deterministic and offline by default, which is what makes every
reported figure reproducible. On top of that, an opt-in LLM mode (`--llm`, or
`Pipeline(use_llm=True)`) adds two learned components behind the existing
interfaces: an **LLM claim extractor** that reads factual claims a docstring or
prose section makes (falling back to the rule extractor if the response does not
parse), and an **LLM rewriter** that turns the human-review remediation
suggestions into concrete proposed edits. The LLM is a **real** backend, auto-detected from four options so it works
out of the box: the **Claude CLI** (`claude` command — zero config, no API key
handling), the **Anthropic API** (`ANTHROPIC_API_KEY`), the **OpenAI API**
(`OPENAI_API_KEY`), or a **local Ollama** server (free, offline). An interactive assistant, `kdd ask <repo> "question"`, answers natural-language
questions grounded in the detector's real findings. With no backend at all the
pipeline stays on the deterministic path unchanged. The benchmark results
below were measured on the deterministic core, so LLM mode is an augmentation,
not a dependency.

### Phase 5 completion (the remaining half)

The Remediation Agent now closes the loop rather than only ranking:

- **Drafted fixes.** Where the correct value is recoverable from ground truth,
  the agent emits a real edit as a unified diff — a dependency documented at the
  wrong major version is rewritten to the manifest version, a link to a moved
  file is repointed. The combined patch is validated with `git apply`; the test
  suite clones the fixture and asserts it applies cleanly.
- **Suggestions, kept separate.** Where the correct replacement is a judgement
  call (a symbol renamed to something unknown, a config key that may need adding
  or removing), the agent writes a worded recommendation instead of a silent
  auto-edit. Automating only the deterministic cases is the honest position.
- **Tickets.** Every surfaced finding becomes a tracker-ready Markdown ticket
  (title, labels, evidence, owner, effort, and the diff when one exists),
  written one-per-file with an index by `--tickets`.

CLI: `--patch` writes the combined applyable diff, `--tickets DIR` writes the
ticket set. Both appear in the Markdown and HTML reports.

### Closing the loop: filing and rewriting

- **GitHub Issues.** `python -m kdd file-issues <repo> --github owner/name`
  turns the generated tickets into real issues (title, Markdown body and labels
  preserved). It is dry-run by default — printing exactly what it would send —
  and files for real only with `--live` and a `GITHUB_TOKEN`.
- **LLM-assisted rewrites (optional).** The suggestion-case fixes route to a
  human by default; `kdd/integrations/llm_rewrite.py` can turn them into concrete
  proposed edits via the Anthropic API when a key is supplied. The default is a
  no-op, so the system still runs fully offline with no key.

### Real-world validation

Beyond the synthetic benchmark, the unchanged detector was run against three
widely-used projects (requests, flask, click; ~15k commits total) — see
`dataset/REAL_WORLD.md`. It surfaces genuine decay (dead documentation links,
paths that no longer exist, a real Python-2-vs-3 version inconsistency) in
well under a second per repo. This run also caught and fixed an over-general
assertion pattern that had read filler prose as a contradiction — real-world
testing improving the detector, with synthetic D8 still at 100/100.

## Results

KDD-Bench-L — 112 repositories, 900 seeded defects, 12 clean controls:

| | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| B1 timestamp heuristic | 0.096 | 0.006 | 0.012 |
| B2 flag everything | 0.080 | 0.125 | 0.098 |
| **Proposed system** | **0.722** | **0.964** | **0.826** |

All nine defect types now detect (D1–D9), with D7 freshness, D8 contradiction and
D9 expertise each at 100/100. The expertise channel scores 1.000 / 1.000 / 1.000,
and the twelve clean control repositories produce **zero** findings.

The 0.722 documentation precision is a benchmark-labelling effect, not false
alarms: each synthetic repo labels a single stale section as D7, but the builder
leaves several *other* sections equally stale. The detector flags those too —
verified as genuinely stale (2025 docs describing code changed in mid-2026, same
churn as the labelled section) — so they score as "false positives" only because
the answer key does not enumerate them. On genuinely clean code (the controls),
precision is perfect.

At scale on real repositories (requests, click, gunicorn — 132k LOC):
doc-to-code link coverage 40/65/83%, claim violation rates 2.5/1.7/19.5%,
throughput ~0.005 minutes per 10k lines.

## The three datasets

| Dataset | Size | Labels from | Used for |
| --- | --- | --- | --- |
| KDD-Bench-L | 900 defects, 112 repos | seeded, exact | precision, recall, per-channel breakdown |
| KDD-CoChange | 28,058 instances, 17 repos | CUP² protocol (IEEE TSE 2023) | scale, link validation |
| KDD-Real | 5 positives, 1,046 negatives, 25 repos | maintainer commits | face validity, false-alarm rate |

## Two findings worth defending

**Filtering, not detection, is the binding constraint.** The untuned detector
reported violation rates of 59–76% on real repositories. Manual audit showed most
were English grammar read as technical claims — "requires authentication",
"needs them", "make arrangements". Six fixes brought this to 1.7–19.5%. This
independently reproduces the central result of DocPrism (2025).

**Per-channel reporting exposes what aggregates hide — and what to fix.** The
per-defect breakdown showed three channels producing nothing. D8 (cross-section
contradiction) detected 0/100 because the detector compared assertions only
within a single file, but the defect spans two (a port stated one way in the
README and another in the deploy notes); the fix normalises each assertion to a
concept noun and compares across every document. D7 (freshness) and D9
(expertise) read 0/100 for a different reason — they depend on `git log`, and
the benchmark had shipped without its `.git` history, so both channels were
starved of authorship and dates. Rebuilding the benchmark with history and
lifting the contradiction weight brought all nine channels to life: recall rose
from 0.839 to 0.964 and expertise to a perfect 1.000, while clean controls stayed
at zero false positives. Without the per-channel view, an aggregate F1 would have
hidden three dead channels.

## Known limitations

- Benchmark defects are synthetic and author-generated; absolute figures reflect
  how detectable the seeded patterns are, not field accuracy.
- Freshness precision on the seeded repos is capped by single-section labelling:
  the detector flags real stale sections the answer key does not enumerate, so
  they count against precision despite being correct. Clean controls: zero FPs.
- Bus factor uses commit history alone — a weak proxy, per Jabrayilzade et al.
- Python and Markdown/reStructuredText only.
- No external benchmark comparison yet; CoDocBench is the intended next step.

Note: the benchmark must be generated with git history (`build_bench_large.py`
creates real backdated commits). The freshness and expertise channels read
per-file authorship and dates from `git log`; without a `.git` directory those
two channels correctly produce nothing.

## External validation — CoDocBench

Beyond our own benchmark, the detector's drift signal was run on **CoDocBench**
(Pai, Devanbu & Ahmed, MSR 2025; 4,573 coupled code/docstring changes from 200
Python projects) — external data the system never shaped. Each record gives an
aligned pair (new code + new docstring) and a stale pair (new code + old
docstring); the diff-aware symbol-reference rule is applied unchanged:

| Operating point | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| High-precision | 0.876 | 0.078 | 0.143 |
| Balanced | 0.646 | 0.306 | 0.415 |

Read honestly: when the detector flags a docstring as stale it is usually right
(precision up to 0.88), so the drift principle transfers to unseen data. Recall
is bounded because ~70% of CoDocBench changes are behavioural/NL rephrasings —
a *different* alignment task from the factual doc/code drift this system targets
— and the rule was **not** tuned on the test split. This is external validation,
not a model-vs-model result: CoDocBench's native task is generation, so there is
no detection leaderboard to sit beside, and the neural baselines (C4RLLaMA,
DocChecker) need GPUs and released weights not run here.
(`python dataset/eval_codocbench.py --data <codocbench>/dataset/test.jsonl`)

## Future work

1. Full model-vs-model comparison on CoDocBench against C4RLLaMA and DocChecker
   (external validation is done; running the neural baselines needs GPUs and the
   released weights). A behavioural-docstring drift channel would also lift
   recall on that benchmark's non-symbol changes.
   that currently route to a human
4. Direct tracker integration (open the generated tickets via the GitHub/Jira API)
5. Code-review and discussion data for expertise attribution
6. Maintainer study: do ranked plans and drafted patches change re-documentation
   behaviour?

## Running it

```bash
pip install networkx
python3 tests/test_kdd.py           # 23 detection/ingest tests
python3 tests/test_remediation.py   # 7 remediation tests (drafted fixes, tickets)
python3 dataset/build_bench_large.py --repos 100 --controls 12
python3 dataset/score.py --repos dataset/repos_large \
    --manifest dataset/manifest_large.json
python3 dataset/compare_baselines.py --repos dataset/repos_large

# Full analysis with the completed remediation output:
python3 -m kdd analyse /path/to/repo \
    --html report.html --patch fixes.patch --tickets tickets/
git apply --check fixes.patch       # the drafted patch applies cleanly
```
