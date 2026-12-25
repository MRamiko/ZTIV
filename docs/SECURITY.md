# Threat model and assurance boundaries

## Assets and trust
- Trusted: task template selection, approval interface, policy object, runtime, tool broker, local process and mock executor.
- Untrusted: external documents, planner proposals and local model output.
- Actions: reading fictional resources, appending to a mock outbox or saving local summaries in memory.

The reference monitor checks a copied map of string arguments and binds calls to a runner-managed session. Exact policy rules are immutable; prerequisite and budget counters are separate and only increase after successful mock effects. The policy graph is validated against cycles and missing dependencies. A malformed action, unknown tool or ambiguous rule fails closed in stateful mode. A lock serializes authorization and mock execution.

Conditional guarantee: assuming complete mediation and correct trusted policies, each successful stateful broker call matches one rule, has satisfied its prerequisites, and cannot exceed its count in a single broker session. This does not imply correctness of the policy itself, safe generated content, or general prompt-injection resistance.

## Important limitations
- Fixed trusted policy templates, not arbitrary natural-language intent extraction; authorization is a local demo approval, not authentication.
- No actual sandbox, process-level isolation, durable authorization state, transactional external writes, distributed concurrency, or replay-resistant external identifiers. Python private attributes are not a security boundary. Trusted code can bypass the broker; the planner interface cannot call tools directly.
- Mock outputs and raw audit logs are appropriate only for fictional data. Production logs need redaction, retention and access controls. Report delivery is represented by an outbox entry; no actual message is transmitted.
- A policy permitting local summary text cannot guarantee its correctness or lack of unwanted content. An authorized destination could still expose sensitive data without content/provenance and information-flow controls.
- The dashboard defaults to constructed proposal sequences, distinct from optional live model trials. Live trials still use synthetic inputs and mock effects. See [LIVE.md](LIVE.md) for scope and limitations.
- The local HTTP server is bound to loopback and checks Host/Origin for API requests; this is not authentication or a production security boundary. Live jobs are in memory, cancellation is cooperative, and an in-flight model response can delay cancellation. Do not expose either server or use it with production credentials.
- No semantic verifier yet. A future verifier must be veto-only, not able to grant authority.
- No production identity, role management or policy signing. SHA-256 display is only a revision fingerprint.
- Baseline and weaker authorization modes deliberately execute unauthorized mock actions and must not be used for real effects.
