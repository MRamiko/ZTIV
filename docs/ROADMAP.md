# Engineering and research roadmap

## v0.1 — local proof of concept (this repository)
- Fixed intent graph, session scope, exact parameters, prerequisites and action counts
- Bounded planner loop with mock execution, audit trace and comparison UI
- Scripted proposals, tested local model interface, reproducible tests and preserved conference evidence

## v0.2 — actual model evaluation
- Implemented: native llama.cpp and Ollama adapters, pinned optional Windows CPU launcher, distinct planner profiles.
- Implemented: live dashboard comparisons, JSONL export and recorded-trial inspection, bounded jobs and cooperative cancellation.
- Implemented: independent fixture-effect oracle, trace replay and aggregate summaries; structural completion, termination, executed violations, blocks and timing reported separately.
- Evaluated: initial CPU pilots, exploratory prompt tuning, frozen repeated 48-trial matrix. Completed a separate 16-trial additional synthetic injection-variant evaluation. See the published aggregate reports.
- Future research: multiple models, held-out workflows and an AgentDojo or appropriate benchmark adapter; explicit attack objectives, content-quality metrics and uncertainty. Do not infer broad security from small synthetic fixtures.

## v0.3 — practical autonomy
- Allow reusable role-scoped templates with resource sets, dynamic limits, read-only defaults and expiring grants.
- Compile arbitrary user requests in a trusted stage, before external content. Validate candidate policies and request clarification for ambiguities.
- Present policy changes for consent only when additional authority is needed; do not auto-expand permissions from untrusted content.
- Add bounded delegation and test whether task utility survives stricter policies.

## v0.4 — isolation and reliability
- Separate planner process/service from credential-holding tool broker.
- Introduce durable state, transactional reservations, idempotency keys, validated schemas and fault recovery.
- Add authenticated policy revisions, protected audit logs and content provenance controls.
- Test against bypass, conflict and malicious tool replies; use only authorized test environments.

