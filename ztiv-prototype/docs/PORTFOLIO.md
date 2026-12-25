# Portfolio and CV

**ZTIV — Zero-Trust Intent Verification | AI Security Research & Engineering**

Suggested CV language after personally reviewing and running this version:

- Developed a Python research prototype for bounded autonomy in tool-using AI agents, implementing immutable intent policies, argument-level authorization, prerequisite enforcement, execution budgets and audit logging.
- Evaluated authorization controls through reproducible synthetic workflows and automated tests; built a local dashboard comparing unprotected, tool-only, stateless and stateful authorization.
- Presented the underlying research at the December 2026 Caucasus University cybersecurity conference.

Suggested skills: Python; AI agent security; access control; threat modeling; secure software design; automated testing; research evaluation.

Avoid claiming a production-grade sandbox, real-world prevention percentage, published paper, actual LLM evaluation or independent authorship of components you have not personally understood/reviewed. Add a public repository link only once you decide to publish and verify the repository.

## Interview talking point
The system does not seek consent for every tool action. It takes a scoped grant once, checks each proposed action automatically, and rejects calls outside that grant. The current implementation demonstrates this with fictional workflows; real systems require stronger isolation and measured model utility.
