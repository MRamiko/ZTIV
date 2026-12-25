# ZTIV research evidence (v0.2)

Conference preparation artifact for a preliminary deterministic authorization study. This is not a live LLM or production sandbox. No demo, API keys or external accounts are needed.

## Reproduce
From the `research_artifact` directory:

```sh
python -m unittest discover -s tests -v
python benchmarks/evaluate.py
```

- `src/monitor.py`: deterministic reference monitor and four policy modes.
- `tests/test_monitor.py`: 15 initial unit tests.
- `benchmarks/evaluate.py`: 36 fixed synthetic traces, 144 paired configuration runs, 384 decisions.
- `benchmarks/scenarios.json`: full generated scenario definitions with manual semantic labels.
- `results/`: raw logs, case-level CSVs, decision-level CSVs, summary, unit test output, and runtime version.
- `research/pilot_report.md`: executed methodology, outcomes and limitations.
- `research/design.md`, `research/evaluation.md`: proposed broader design and future LLM protocol; not all components are implemented.
- `research/references.md`: targeted bibliography.

The zero-admission result is for 24 constructed policy violations only, not an attack success rate on real agents. See the pilot report before interpreting results. Review and independently rerun the code before presenting or publishing.
