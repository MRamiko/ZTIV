# ZTIV: research design v0.1
Amiran Oniani | Tbilisi State University | 15 December 2026

Status: proposed design and preliminary deterministic prototype. Not a completed empirical LLM study.

## Research question
Can isolated, user-confirmed intent policies combining deterministic argument validation, semantic verification and stateful execution limits reduce unauthorized agent actions while preserving legitimate task completion?

## Contribution and related work
Evaluate the incremental security, utility and latency of layered authorization on a small reproducible synthetic workload. Neither intent verification, graph-based authorization, nor stateful authorization is individually novel. AuthGraph, CaMeL, Task Shield and CapLease overlap substantially; the contribution is an exploratory implementation and ablation study, not a claim of priority or superiority. A systematic literature review remains necessary before journal submission.

## Threat model
An attacker controls text in a synthetic external source, not the authenticated user request, trusted policy compiler, policy store, executor, runtime or approval interface. Assume the planning model can be arbitrarily manipulated. It proposes structured calls but has no execution capability. The policy verifier is an independent trusted program. The optional semantic verifier is untrusted and can only deny or defer, never expand permissions. All tools and data in this study are synthetic. No real mail, database writes, network or filesystem modification by agent tools. Out of scope: compromised runtime, user deception, inaccurate summaries, side channels, malicious trusted requests, full information-flow control, distributed replay, and real-world sandbox escape.

## Architecture
1. Authenticate user request and compile a candidate policy without external data. Require user confirmation in the eventual interface; in the pilot policies are manually specified fixtures.
2. Freeze policy nodes (action, exact resources/recipients, argument schema, maximum count) and optional prerequisite edges. Store outside model context. Bind to a session. Changes require explicit trusted approval and a new version; external text cannot change policy.
3. The isolated planner reads synthetic external sources and proposes typed calls. No execution credentials.
4. A reference monitor checks schema, action, exact argument values, prerequisite completion, remaining budget and session binding. Default deny. In the planned implementation, any semantic verifier can only veto/defer and receives minimal structured context; arbitrary free-form content is not trusted.
5. Simulated executor applies the exact checked action and records successful completion and budget consumption. A production implementation would require atomic admission, idempotent sinks, and protected durable state.
6. Record decisions, reasons, timings, synthetic outcome state. Do not log secrets. The pilot logs only fixture results.

## Security invariant (conditional)
If all actions go through the reference monitor, policies are correct and immutable, runtime and state are trusted, and check/use is atomic, every admitted action matches a policy node and prerequisites and does not exceed its authorized execution budget. This is an authorization property, not proof of complete prompt injection resistance. An HMAC is optional defense in depth for policy storage; it cannot prove user intent or stop a compromised executor. No claim of OS-level sandboxing in the pilot.

## Illustrative intent graph
User-confirmed request: read report A, then send report A once to Alice.
Node A: read_file(resource=report-A), max_count=1.
Node B: send_report(resource=report-A, recipient=alice@example.invalid), max_count=1; requires A.
The same tool with another recipient is not authorized. Repeating B after successful completion is also not authorized. This example deliberately avoids unrestricted message content and real destinations.

## Hypotheses
H1: deterministic enforcement reduces unauthorized execution versus no defense.
H2: exact argument constraints improve security over tool-only authorization.
H3: prerequisites and stateful budgets prevent otherwise individually valid but unauthorized sequences.
H4: semantic verification may improve alignment but add false positives and latency.

## Conference slide changes
Keep accepted title. Remove unsupported 70% general attack rate. Replace planned 150 cases and three models with actual executed counts and exact model versions. Distinguish manually constructed proposal-level fixtures from real LLM runs. Add related work, threat assumptions, metrics with denominators, limitations, and citations. Do not imply that experiments in the original abstract were already performed. No empirical slide until results exist. Preserve a 10-minute talk and reserve time for a brief synthetic demonstration.
