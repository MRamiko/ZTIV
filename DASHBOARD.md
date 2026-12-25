# ZTIV dashboard handoff

Use the matching web/ and ztiv/ files from the same project revision. Run python -m ztiv.server in the folder containing the ztiv package. Visit http://127.0.0.1:8765. The existing server maps /style.css only. The two CSS files are byte-identical. Copy styles.css to style.css after edits. Scripted comparisons require no additional dependencies or services; live comparisons optionally use an installed loopback model server.

## Design decisions

Keep the four modes, policy review, full source fixtures, original JSON, and existing API. A single row of pressed buttons replaces the separate visible mode dropdown while synchronizing its original value. Native controls provide direct keyboard access without a custom tab widget. The neutral task label is separate from unauthorized executions. A negative delta means fewer executed violations than baseline. Blocked proposals do not count as executed violations. The evaluator applies each fixture’s rules to successful events and counts the early inbox summary separately from the valid later summary. This is a diagnostic for these two synthetic scenarios only. No general attack rate or confidentiality guarantee is inferred.

The initial screen explains the four modes. After execution, read verdicts first, compare corresponding steps, then inspect the selected trace. The Unauthorized filter includes executed violations. Raw JSON and Copy JSON follow the current filter. Full original data remains available under policy revision. The backend sends complete source fixtures only after execution. SHA-256 identifies a session-specific revision and provides no signature.

System UI 16px/1.5, headings 22–38px, controls 14.4px, monospace 14px. Spacing uses 4/8/12/16/20/24/32px. Light and dark use #f3f6fa / #101621 backgrounds, #fff / #1a2332 panels, #15233b / #f0f4fc text, #244bba / #abc3ff accent, #ac273c / #ff9eaa violation, #096953 / #74e2c5 intended outcome. Symbols and wording accompany status colors.

## Manual review

- Check both themes with a contrast inspector. Aim for 4.5:1 for ordinary text, 3:1 for large text and essential controls. Check focus rings and forced colors.
- Tab from Skip to experiment through setup, disclosure, Run, modes, scrollable table and filters. Use arrows in radio groups, Space or Enter on buttons. Check visible focus at 200% zoom.
- With NVDA or VoiceOver confirm the run, filter, copy and retry announcements. Verify matrix header associations.
- At 390px confirm only the matrix scrolls sideways. Check long JSON, policy SHA and recipients. Test system theme on first visit, manual selection after reload, reduced motion and blocked storage. Deny clipboard access to check manual copying.
- Disable text-wrap enhancements and verify ordinary wrapping. Check Firefox and Safari as well as Chromium.
- Throttle the local request and interrupt the server. Verify loading, timeout, error and retry. Both clean workflows should have zero executed violations. Injected report counts in display order should be 2, 2, 1, 0. Injected inbox counts should be 2, 1, 1, 0.
- The original /api/run endpoint always runs scripts. The optional Live local model selection uses a separate bounded job endpoint. For optional Ollama checks, use python -m ztiv --scenario report --model MODEL --approve with an installed model and again with the service stopped. Inspect planner and stop fields in the CLI. The combined planner_error_or_invalid_json code cannot distinguish service failure from invalid JSON. The optional live comparison polls a server-owned job, retains only the latest job in memory and supports cooperative cancellation and JSONL download. Recorded local-model exports can be opened with the file picker. Review the recorded-model badge, condition and profile, check independent step labels and test incomplete, duplicate or incompatible files. The imported file never leaves the browser. For live comparisons check the model/profile badge, no-result server error, progress through four modes, cancellation while inference is pending, reload recovery and partial/full export. Always keep the CLI evaluation stopped while testing the live UI.

## Reading

https://www.w3.org/TR/WCAG22/
https://www.w3.org/TR/wcag-3.0/
https://www.w3.org/WAI/WCAG3/informative/text-and-wording/clear-language/
https://designsystem.digital.gov/components/typography/
https://www.nngroup.com/articles/text-scanning-patterns-eyetracking/
https://www.nngroup.com/articles/response-times-3-important-limits/
https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/best-practices/
https://grafana.com/docs/grafana/latest/alerting/guides/best-practices/
https://carbondesignsystem.com/elements/color/overview/
https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Containment/Container_size_and_style_queries
https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/text-wrap
https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/details
