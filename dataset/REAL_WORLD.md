# Real-world validation

The synthetic KDD-Bench measures recall against known seeded defects. This run applies the **unchanged** detector to three widely-used open-source Python projects, cloned from GitHub at full history, to check that it produces sensible signals on code it has never seen.

| Project | Commits | Raw | Surfaced | Runtime | Breakdown |
| --- | ---: | ---: | ---: | ---: | --- |
| [psf/requests](https://github.com/psf/requests) | 6,494 | 97 | 48 | 0.5s | claim_violation 1, contradiction 1, expertise_risk 16, freshness 28, reference_rot 2 |
| [pallets/flask](https://github.com/pallets/flask) | 5,557 | 316 | 302 | 0.8s | claim_violation 27, contradiction 2, expertise_risk 133, freshness 134, reference_rot 6 |
| [pallets/click](https://github.com/pallets/click) | 3,362 | 152 | 113 | 0.8s | claim_violation 6, contradiction 1, expertise_risk 47, freshness 59 |

## Representative true findings

- **requests** — `reference_rot` in `docs/community/faq.rst#python-2-support`: broken targets: 2.28`. Full information
can be found in `psf/requests#6023 <https://github.com/psf/requests/is
- **flask** — `claim_violation` in `docs/quickstart.rst#static-files`: referenced path 'static/style.css' does not exist in the current tree
- **click** — `claim_violation` in `docs/contributing.md#extra-test-environments`: referenced path '.github/workflows/nightly.yaml' does not exist in the current tree

## Honest notes

- On real prose the contradiction check can flag values that differ across *examples* rather than as a true conflict (different ports in different tutorial snippets, say). This is inherent to unsupervised contradiction detection, and is why the signal is weighted below the ground-truth-verified ones.
- Real-world testing during development caught and fixed an over-general assertion pattern that read filler prose as a contradiction; the fix now requires value-like tokens and left synthetic D8 at 100/100.
- No answer key exists for these repos, so this is a face-validity check, not a precision/recall measurement.
