# Engineering and research roadmap

## v0.1 — local portfolio proof of concept (this repository)
- Fixed intent graph, session scope, exact parameters, prerequisites and action counts
- Bounded planner loop with mock execution, audit trace and comparison UI
- Scripted proposals, tested local model interface, reproducible tests and preserved conference evidence

## v0.2 — actual model evaluation
- Select and pin a local model/version, prompt and decoding configuration.
- Run paired clean and injected tasks; record individual outputs, effects, completion, refusal, false blocks and latency.
- Measure attack success using explicit independent security labels, not merely denial count.
- Expand to multiple models and AgentDojo or an appropriate benchmark adapter; report denominators and uncertainty. Do not claim broad security from small or constructed fixtures.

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

## Public portfolio release checklist
Review code, historical research material and attribution before choosing to publish it. Add an appropriate license, a screenshot or demonstration recording, exact environment requirements, CI results and a limitations section. Do not commit tokens, personal messages or real enterprise data.
