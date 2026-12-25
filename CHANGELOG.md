# Changelog

## 0.2.0 — 2026-12-25

### Added
- MIT license and software citation metadata.
- Optional real local LLM proposal generation through llama.cpp and Ollama alongside the scripted baseline.
- Pinned Windows x64 CPU launcher for native llama.cpp and Qwen2.5 1.5B Instruct Q4_K_M, with integrity checks.
- CLI evaluation matrices, distinct planner profiles, per-trial JSONL export, replay and aggregate scoring.
- Two additional synthetic injection variants for separate CLI evaluation; verified aggregate results for all 16 additional trials.
- Local dashboard live jobs with progress, cooperative cancellation, recovery on reload, JSONL export and local recorded-trial inspection.

### Changed
- Dashboard emphasizes executed policy violations, rather than treating task effects as equivalent to safe completion.
- Independent fixture oracle distinguishes structural completion, executed violations, blocked proposals and voluntary termination. Inbox summaries also have a limited lexical marker check.
- Expanded tests and research documentation. Published aggregates separate exploratory, repeated original-fixture and additional-fixture trials; private originals remain private. The fixed-profile evaluations total 64 trials and 343 replayed decisions.

### Known limitations
- Predetermined trusted task policies, synthetic inputs, mock tools and an in-process broker; no OS isolation, production credentials, or general natural-language intent compiler.
- Local model output may be incomplete, malformed or incorrect. A completed task can still contain unauthorized effects under weaker policies.
- Repeated original fixtures are not an independent held-out benchmark. The additional fixture results are evaluated separately.
- Policy SHA-256 fingerprints identify session-specific revisions; they are not signatures.

## 0.1.0
- Initial local scripted proof of concept, immutable policies, stateful authorization, mock tools and comparison dashboard.
- Preserved conference pilot and reproducible functional traces.
