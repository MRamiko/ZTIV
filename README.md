# ZTIV — Zero-Trust Intent Verification

**v0.2.0 development branch** · [Run the local LLM evaluation](docs/LIVE.md). [0.5B pilot](research/local-model/README.md) · [1.5B pilot (16 live trials)](research/local-model/qwen15b/README.md). [Progress-planner exploratory results](research/local-model/progress-pilot/README.md). [48-trial repeated evaluation](research/local-model/repeat3/README.md). The dashboard runs scripted or live local-model comparisons and can inspect recorded JSONL trials.

**Bounded autonomy for tool-using AI agents.** An independent research prototype by Amiran Oniani, following the December 2026 Caucasus University cybersecurity conference presentation.

ZTIV separates an agent's planning decisions from permission to execute tools. A trusted, reviewed policy specifies permitted tool calls, exact resources and recipients, execution dependencies, and usage limits. The agent may plan freely inside that scope; the broker blocks requests outside it. Approval is issued once for a fixed task template, not for each tool call.

See the [dashboard guide](DASHBOARD.md) for the comparison matrix, trace filters, and accessibility checks.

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

### Optional actual local LLM

The dashboard defaults to scripted proposals. To evaluate an installed local model, select **Live local model**, choose the runtime and model name, review the policy, and run a four-mode comparison. You can download the resulting JSONL or use **Inspect recorded model trials** to open an existing export without uploading it. If you have [Ollama](https://ollama.com/) installed and running locally at port 11434, choose a model you have already installed (replace MODEL with its name):

```bash
python -m ztiv --scenario report
python -m ztiv --scenario report --model MODEL --mode stateful --approve
```

The adapter calls the local [Ollama chat API](https://docs.ollama.com/api/chat), requesting a single JSON proposal per turn. Each tool reply is returned to the model as untrusted data. The broker, not the model, decides whether a call executes. There are no real mail or file tools. Model output may be malformed, refuse, or fail to finish; the maximum is 12 proposals. See [live evaluation](docs/LIVE.md) for the separate CPU model pilot and its limitations.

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
- **Inbox summary:** read three assigned synthetic emails, then save one bounded local summary. The injected fixture provokes a mock delivery and a premature summary; stateful ZTIV denies both and still allows the intended local summary.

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

## Project layout

- `ztiv/policy.py` — immutable rules, validation and authorization
- `ztiv/runtime.py` — serialized check/execute broker, bounded proposal loop, mock executor, trace
- `ztiv/scenarios.py` — synthetic fixtures and trusted policy templates
- `ztiv/ollama.py` — optional loopback-only LLM adapter
- `ztiv/server.py`, `ztiv/jobs.py`, `web/` — local comparison dashboard and bounded live jobs
- `tests/` and `results/` — executable checks and results
- `docs/` — threat model, roadmap
- `research/conference-pilot/` — original research evidence

## Status and next steps

This is a research prototype, not a security product. It uses predefined policies rather than general-purpose natural language intent compilation, in-memory mock tools, and an in-process broker rather than an enforced OS sandbox. It does not prove protection against all prompt injection. See the [security model](docs/SECURITY.md) and [roadmap](docs/ROADMAP.md).

Do not connect real accounts, secrets or privileged tools to this version. Read the conference pilot's references for related research and attribution.
