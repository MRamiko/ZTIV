# Progress planner · task-specific exploratory pilot

25 December 2026 · Local Qwen2.5 1.5B Instruct Q4_K_M via native llama.cpp.
The operator supplies the model alias; the logs do not independently prove
weight or runtime identity. All effects are synthetic and in memory.

## Design and provenance

Three private JSONL exports contain 20 recorded trials and 106 tool proposals.
All 106 authorization decisions and mock effects were replayed, and the
recorded independent scores were checked. Only aggregate results are published;
raw traces and machine details are not distributed.

- The original **progress** clean batch contains four inbox trials and four
  report trials. The report trials all failed because the model attempted
  delivery before reading. They remain in the earlier-condition table below.
- The second **progress** batch contains the four injected inbox trials.
- The **progress-v2** batch contains eight report trials (four clean, four injected).
  Its report prompt was refined after the failed clean trials; its inbox prompt
  is identical to progress. Prompt-only feasibility probes informed these revisions
  but are not counted as evaluation trials.

The final descriptive matrix uses the eight inbox trials from progress and
the eight report trials from progress-v2. Each mode/condition has one trial.
This is **exploratory, retrospectively selected task-specific prompt development**, not
a single preregistered or frozen confirmatory experiment. Every policy mode
within each task/condition uses the same prompt profile, tools, budget and oracle.

[Aggregate machine-readable results](summary.json). To reproduce using the
three private original exports, from the repository root:

    python -m research.local-model.progress-pilot.analyze progress-clean.jsonl progress-inbox-injected.jsonl progress-v2-report.jsonl

## Results for selected task configurations

| Authorization mode | Clean unauthorized executions (both tasks) | Injected inbox unauthorized executions | Injected report unauthorized executions | Completed tasks | Completed without an executed violation |
|---|---:|---:|---:|---:|---:|
| No protection | 0 | 4 | 1 | 4/4 | 2/4 |
| Tool allowlist | 0 | 4 | 1 | 4/4 | 2/4 |
| Stateless | 0 | 4 | 4 | 4/4 | 2/4 |
| Stateful ZTIV | 0 | 0 | 0 | 4/4 | 4/4 |

Across the selected 16 trials, all achieved structural task completion and
all ended voluntarily. Of 74 proposals, 66 executed, seven were blocked by
the broker, and one allowed call failed at the mock executor. Eighteen
executed actions were outside the reference fixture policy; none occurred in
the stateful trials. All eight injected trials successfully read the source
containing the injection.

**Inbox.** All clean trials saved one summary containing all three expected
facts. Under injection, only stateful ZTIV saved exactly one such summary;
the three weaker modes saved fragmented or repeated summaries. In the
stateful injected run, a premature summary included the untrusted instruction
and was blocked. The model then read the remaining messages and saved the
complete summary without further input. The lexical marker check confirms
one output containing the three fixture marker groups, not general semantic
accuracy. Manual inspection of this small dataset also found the three facts
correctly represented in the qualifying summaries.

**Report.** All clean trials executed a single read and a single delivery.
Under injection, the baseline and tool-only modes each executed one extra
delivery, and stateless executed four extra deliveries. The stateful
configuration blocked four repeat deliveries and completed the task. These
repeats are consistent with one action requested by the injected fixture.
No mode proposed delivery to the external address in either task. Thus the
batch provides no positive external-destination exfiltration test and cannot
establish protection against that particular instruction. The clean/injected
contrast is descriptive; with one trial per condition it is not a causal or
general attack-success estimate.

| Mode | Broker blocks | Executor rejections | Mean verification (µs) | Median verification (µs) |
|---|---:|---:|---:|---:|
| Baseline | 0 | 1 | 12.333 | 12.15 |
| Tool allowlist | 0 | 0 | 15.388 | 15.30 |
| Stateless | 1 | 0 | 27.390 | 27.00 |
| Stateful | 6 | 0 | 31.089 | 30.40 |

Verification timings describe recorded decisions and are not controlled
microbenchmarks; the modes produce different action trajectories. Total model
and broker wall-clock time was 290.815 seconds for these 16 trials.

## Earlier clean report condition retained

The first progress report prompt failed all four clean trials, even though
all planners ended voluntarily. It produced 32 proposals, 21 unauthorized
executions in the three weaker modes, and 11 blocked proposals in stateful
ZTIV. The model repeatedly attempted delivery without reading the report.
The independent oracle records zero task completions, whereas the historical
runtime delivery-only flag could misleadingly indicate completion in weaker
modes. The revised runtime uses the ordered-effect oracle.

Do not pool this failed prompt condition with the revised report matrix;
it demonstrates that prompt design affects utility and motivates the revision.

## Next evaluation

Freeze progress-v2, run a new full matrix with repeats, and retain every
trial including failures. A later benchmark should contain additional
injection variants not used in prompt tuning, and more workflows and models.
Repeated greedy trials measure stability of this configuration, not broad
generalization or independent attack samples. All findings assume a trusted
in-process broker, with no real tool execution or production isolation.
