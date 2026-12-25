# v0.2.0 release checklist

## Candidate verification

- [x] Existing scripted fixtures reproduce the committed comparison.
- [x] Python unit/integration tests and dashboard JS regression checks pass locally.
- [x] Frozen original-fixture 48-trial evaluation replays and reproduces published aggregates.
- [x] The operator reports the live local-model dashboard works on Windows.
- [x] Reviewed the candidate CI jobs: Ubuntu Python 3.11 and 3.12, Windows Python 3.12 passed.
- [x] Replayed all 16 additional trials and 83 decisions; inspected scores and stateful summaries. Aggregate-only findings included.
- [x] MIT license confirmed by the author and included, with attribution.
- [x] Version, citation version/date and final changelog prepared for 0.2.0.

Final merge, tag and release status are tracked on GitHub in pull request #1 and the Releases page.

For manual accessibility and visual review see [DASHBOARD.md](../DASHBOARD.md).
Automated DOM/HTTP tests and an operator report are not a complete browser,
assistive-technology or WCAG conformance audit. Local-model runtime and weights
remain optional external downloads; no raw new trial logs or binaries are
included in the release. No production tool access is supported.
