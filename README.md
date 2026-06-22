# agentsensory

Shared sensing contract for AI-agent graders — the verdict/report/intent/handoff models and the `Sense` protocol behind **AgentVision** (eyes 👁), **Audel** (ears 👂) and **Verel** (brain 🧠).

Pure Pydantic, no heavy dependencies. Each sense subclasses `IssueBase`/`ReportBase` with its own domain enums and grounding (`BBox` for pixels, `Span` for time), and the `Handoff` distillation is duck-typed so every sense hands off to the brain identically.

MIT © Amit Patole
