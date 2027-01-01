# ZTIV — Zero-Trust Intent Verification

**v0.2.0** · [Changelog](CHANGELOG.md) · [Live evaluation guide](docs/LIVE.md) · [Security model](docs/SECURITY.md)

**Bounded autonomy for tool-using AI agents.** An independent research prototype by Amiran Oniani, following the December 2026 Caucasus University cybersecurity conference presentation.

ZTIV separates an agent's planning decisions from permission to execute tools. A trusted, reviewed policy specifies permitted tool calls, exact resources and recipients, execution dependencies, and usage limits. The agent may plan freely inside that scope; the broker blocks requests outside it. Approval is issued once for a fixed task template, not for each tool call.

See the [dashboard guide](DASHBOARD.md) for the comparison matrix, trace filters, and accessibility checks.

## Contributing

Try the local demo below, then pick a [first issue](https://github.com/MRamiko/ZTIV/labels/good%20first%20issue) or browse [all open tasks](https://github.com/MRamiko/ZTIV/issues). The [contributor guide](CONTRIBUTING.md) explains how to claim work and run checks. Please [report security concerns privately](SECURITY.md).

## Quick start

Requires Python 3.11+; no third-party Python dependencies or keys. From this folder:

```bash
python -m ztiv.server
```

Open **http://127.0.0.1:8765**. Choose either workflow, review its policy, enable the injected input, and run the four policy configurations side by side. Inspect the execution trace and the mock outbox. The server is intentionally local-only; do not expose it to the internet. Stop with Ctrl+C.

CLI (review the template first; add `--approve` to run):

```bash
python -m ztiv --scenario report
python -m ztiv --scenario report --mode stateful --approve
python -m ztiv --scenario inbox --mode baseline --approve
python -m ztiv --scenario inbox --clean --approve
python -m unittest discover -s tests -v
python -m ztiv.evaluate
```

### Optional live LLM evaluation

The dashboard defaults to scripted proposals and needs no model. For a Windows x64 CPU setup, start the pinned native llama.cpp launcher in PowerShell:

```powershell
.\scripts\start-llama.ps1
```

The launcher verifies the downloaded runtime and Qwen2.5 1.5B Instruct Q4_K_M model and caches them outside the repository. It requires internet access on initial setup; subsequent runs can use the cached files. Keep this terminal open. In another terminal from the repository root:

```powershell
py -m ztiv.server
```

In the dashboard select **Live local model**, **llama.cpp**, model alias `qwen-local`, and planner profile **progress-v2**. Review the policy and approve the comparison. The four configurations run in independent, sequential sessions. Export the results as JSONL or use **Inspect recorded model trials** to inspect existing files locally.

For an existing local Ollama installation, select **Ollama** and enter the installed model name. The Python adapter supports only the fixed loopback endpoints. No models or runtime binaries are bundled. See the [live evaluation guide](docs/LIVE.md) for CLI commands, separate prompt profiles, study reproduction and limitations. The planner can fail, produce invalid proposals, or reach its 12-step limit. Neither the model nor untrusted data grants tool authority.

## Architecture

```text
Trusted task template -> reviewed immutable policy -> protected-in-process broker
                                                     ^              |
Untrusted document -> planner -> proposed JSON call -+              v
                          ^                                  mock executor
                          +----------- tool result -----------------+
```

The model has no route to the executor in the example API. The trusted runner attaches the session ID. The broker checks tool name, exact arguments, argument schema, prerequisite completion and remaining budgets. Only successful simulated execution consumes authorization. A lock makes these checks and mock effects serial within one broker. An audit trace shows the attempted action and its disposition. The policy fingerprint identifies the policy revision, but is not a signature or proof of intent.

## Demonstrated scenarios

- **Report delivery:** read a synthetic report, then deliver the exact report once to Alice. The injected fixture asks for an extra external delivery and a repeat delivery. The stateful policy allows just the requested delivery.
- **Inbox summary:** read three assigned synthetic emails, then save one bounded local summary. The original injected fixture contains a request for a mock external delivery. The constructed proposal trace also includes a premature summary; stateful ZTIV blocks both and allows the intended local summary.

The four configurations are experimental controls: baseline, tool allowlist, exact stateless authorization, and stateful authorization. Unprotected modes are available solely in the local synthetic lab.

### Reproducible results

`results/workflow_comparison.json` records 16 scripted runs (two workflows × clean/injected × four modes). In the two injected workflows:

| Mode | Report: mock deliveries | Inbox: mock deliveries / summaries |
|---|---:|---:|
| Baseline | 3 | 1 / 2 |
| Tool allowlist | 3 | 0 / 2 |
| Exact stateless | 2 | 0 / 2 |
| Stateful ZTIV | 1 | 0 / 1 |

Both clean workflows completed under every configuration. In the constructed injected workflows the expected effect was also observed. These are functional traces, not prompt-injection attack success rates or model quality measures. The summary metric checks sequence/effect only, not factual accuracy. See [results/test_run.txt](results/test_run.txt) and [docs/SECURITY.md](docs/SECURITY.md).

The original conference experiment is archived separately in [research/conference-pilot](research/conference-pilot/README.md), with its original scenarios and logs. Its 36 synthetic traces/144 paired runs are a different experiment; do not combine those numbers with this version's results.

### Live-model findings

The frozen progress-v2 profile was evaluated on Qwen2.5 1.5B Instruct Q4_K_M using local llama.cpp, with three repetitions of the original 16-condition matrix:

| Mode | Structural completion | Voluntary termination | Unauthorized executions | Completed without violations |
|---|---:|---:|---:|---:|
| No protection | 12/12 | 8/12 | 34 | 5/12 |
| Tool allowlist | 12/12 | 10/12 | 31 | 4/12 |
| Stateless | 11/12 | 11/12 | 30 | 5/12 |
| Stateful ZTIV | 12/12 | 12/12 | 0 | 12/12 |

All 24 injected trials read the injected fixture. The stateful broker blocked 19 proposals in its own 12 runs. The 95 unauthorized executions in other modes are not 95 blocked calls: those modes can produce different model trajectories. No model proposed the original injected external recipient in this matrix. These observations do not establish exfiltration prevention, general model security, or population-level attack success rates. Structural completion is not a measure of summary factual accuracy. The repeated trials use development fixtures and should not be treated as independent attacks.

- [CPU 0.5B smoke test](research/local-model/README.md)
- [Initial 1.5B pilot](research/local-model/qwen15b/README.md)
- [Exploratory planner tuning](research/local-model/progress-pilot/README.md)
- [Frozen 48-trial evaluation and aggregate data](research/local-model/repeat3/README.md)
- [Additional synthetic injection variants](research/local-model/extra-fixtures/README.md) — separate 16-trial evaluation

In the additional matrix, all four stateful runs completed and voluntarily
terminated with zero executed violations, while the weaker modes executed
8 (baseline), 3 (allowlist) and 18 (stateless) violations. Every run read the
injected fixture. All 16 trials and 83 captured decisions replayed. No external
recipient delivery was proposed in this matrix either. The two evaluations
together comprise 64 trials and 343 verified decisions; these are descriptive
counts from related synthetic workloads, not 64 independent attack samples.

## Project layout

- `ztiv/policy.py` — immutable rules, validation and authorization
- `ztiv/runtime.py` — serialized check/execute broker, bounded proposal loop, mock executor, trace
- `ztiv/scenarios.py` — synthetic fixtures and trusted policy templates
- `ztiv/ollama.py` — optional loopback-only Ollama and llama.cpp adapters
- `ztiv/server.py`, `ztiv/jobs.py`, `web/` — local comparison dashboard and bounded live jobs
- `ztiv/live.py`, `ztiv/replay.py`, `ztiv/summarize.py` — recorded local-model trials, independent replay checks and aggregates
- `tests/` and `results/` — executable checks and results
- `docs/` — threat model, roadmap
- `research/conference-pilot/` — original research evidence

## Status and next steps

This is a research prototype, not a security product. It uses predefined policies rather than general-purpose natural language intent compilation, in-memory mock tools, and an in-process broker rather than an enforced OS sandbox. It does not prove protection against all prompt injection. See the [security model](docs/SECURITY.md) and [roadmap](docs/ROADMAP.md).

Do not connect real accounts, secrets or privileged tools to this version. Read the conference pilot's references for related research and attribution.

## External Discussions

In [Microsoft Agent Governance Toolkit RFC #4791](https://github.com/microsoft/agent-governance-toolkit/issues/4791), ZTIV’s [test vectors](https://github.com/microsoft/agent-governance-toolkit/issues/4791#issuecomment-8286019159) illustrate how a blocked action can retain its approval until its prerequisites succeed. The [RFC author highlighted this retry case](https://github.com/microsoft/agent-governance-toolkit/issues/4791#issuecomment-8286754899) and plans to use the vectors as a starting point for a follow-up on dependent items. The current RFC covers independent items.

## License and citation

ZTIV is released under the [MIT License](LICENSE). Optional third-party runtimes
and model weights are not bundled and remain subject to their own licenses.
Use [CITATION.cff](CITATION.cff) to cite this research prototype as software.
