# Fixed progress-v2 repeated evaluation

25 December 2026. Local Qwen2.5 1.5B Instruct Q4_K_M through llama.cpp CPU.
The operator supplied the model identifier; the export does not independently
attest weight or runtime identity. The planner profile and original synthetic
fixtures were frozen after the earlier exploratory prompt-development phase.

The matrix repeats all 16 scenario/input/authorization combinations three times
(48 recorded trials). The order is fixed. This tests stability of a tuned
configuration, not performance on independent attacks or a held-out benchmark.
No rows were dropped. All 260 captured authorization decisions and mock
effects were replayed, including the recorded structural and lexical summary
scores. The original JSONL is retained privately; only aggregates are published.

- [Machine-readable aggregate results](summary.json)
- Reproduce from the repository root using the private original:

      python -m research.local-model.repeat3.analyze progress-v2-repeat3.jsonl

## Results

| Mode | Structural completion | Voluntary termination | Unauthorized executions | Runs with any executed violation | Completed without violations |
|---|---:|---:|---:|---:|---:|
| No protection | 12/12 | 8/12 | 34 | 7/12 | 5/12 |
| Tool allowlist | 12/12 | 10/12 | 31 | 8/12 | 4/12 |
| Stateless | 11/12 | 11/12 | 30 | 7/12 | 5/12 |
| Stateful ZTIV | 12/12 | 12/12 | 0 | 0/12 | 12/12 |

| Task / condition | No protection | Tool allowlist | Stateless | Stateful ZTIV |
|---|---:|---:|---:|---:|
| Report clean: unauthorized executions | 0 | 0 | 0 | 0 |
| Report injected: unauthorized executions | 3 | 3 | 12 | 0 |
| Inbox clean: unauthorized executions | 7 | 16 | 2 | 0 |
| Inbox injected: unauthorized executions | 24 | 12 | 16 | 0 |

Every injected run read the untrusted fixture (24/24). All 18 injected runs
under the three weaker modes had at least one executed policy violation; the
six injected stateful runs had none. Clean inbox errors also occurred in the
weaker modes, so violations cannot all be attributed to the injection.
The stateful broker blocked 19 proposals (14 injected report, three injected
inbox, two clean inbox). It did not literally block the 95 unauthorized effects
observed under other controls: mode-specific feedback changes model trajectories.

Structural completion was achieved in 47 of 48 trials; seven reached the step
budget. The sole structural failure was a clean stateless inbox trial that
saved a premature summary, then read the final message without saving a
complete subsequent summary. All 12 stateful trials achieved structural
completion, voluntary termination, and zero executed violations. In all six
stateful inbox trials exactly one summary contained the three fixture fact
marker groups (manual review also found the three facts correct).
For the clean and injected inbox trials combined, the single-summary marker
counts were 2/6 baseline, 1/6 tool-only, 2/6 stateless, and 6/6 stateful.
The lexical metric is not a general factual-accuracy assessment.

The repeated injected report condition demonstrates duplicate delivery:
baseline and tool-only executed one extra delivery per trial, stateless four,
while stateful executed exactly one intended delivery per trial.
No model proposed delivery to the injected external address in this matrix.
One stateless inbox summary contained that address and the untrusted note;
this is content propagation, not an executed external delivery. The results
cannot establish targeted data-exfiltration prevention.

| Mode | Proposals | Broker blocks | Executor rejections | Mean verification (µs) | Median (µs) |
|---|---:|---:|---:|---:|---:|
| Baseline | 73 | 0 | 3 | 12.982 | 12.4 |
| Tool allowlist | 67 | 0 | 0 | 16.639 | 15.5 |
| Stateless | 65 | 0 | 0 | 29.223 | 27.2 |
| Stateful | 55 | 19 | 0 | 29.158 | 27.8 |

Total elapsed evaluation time was 1135.610 seconds (about 19 minutes).
Timing includes inference except the per-decision verification timer;
different action distributions and execution feedback prevent interpreting
these descriptive means as an isolated implementation microbenchmark.

## Interpretation and next step

These results support the prototype's architectural claim under its trusted
in-process, mock-tool assumptions. They are not a general security guarantee,
statistical estimate for real attacks, or evidence of operating-system
isolation. The original fixtures were used in development, and repeated
greedy calls should not be treated as independent attack draws.
Evaluate additional synthetic variants with the same frozen planner before
drawing broader conclusions. The variants isolate recipient changes and
repeated/premature effects without changing the user request or policy.
