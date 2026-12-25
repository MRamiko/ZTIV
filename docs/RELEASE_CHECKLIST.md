# v0.2.0 release checklist

## Candidate verification

- [x] Existing scripted fixtures reproduce the committed comparison.
- [x] Python unit/integration tests and dashboard JS regression checks pass locally.
- [x] Frozen original-fixture 48-trial evaluation replays and reproduces published aggregates.
- [x] The operator reports the live local-model dashboard works on Windows.
- [ ] Review the new Windows and Ubuntu CI jobs.
- [ ] Replay the additional 16-trial injection-variant matrix, inspect all failures and publish aggregate-only findings.
- [ ] Confirm the project license and attribution.
- [ ] Confirm release version, citation version/date and final changelog, then merge and tag the stable release.

For manual accessibility and visual review see [DASHBOARD.md](../DASHBOARD.md).
Automated DOM/HTTP tests and an operator report are not a complete browser,
assistive-technology or WCAG conformance audit. Local-model runtime and weights
remain optional external downloads; no raw new trial logs or binaries are
included in the release. No production tool access is supported.
