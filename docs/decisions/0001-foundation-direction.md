# Decision 0001: FlowGuard foundation direction

- Status: proposed
- Date: 2026-12-18
- Context: the product brief proposes a broad workflow reliability platform, while available competitor documentation shows mature durable execution, retries, webhook monitoring, and replay already exist. The repository currently describes Docubase, and its Git metadata cannot be read.

## Decision proposed
Explore FlowGuard as a focused developer failure investigation and controlled recovery experience, beginning with deterministic simulated workflows and a modular monolith. Keep PostgreSQL as the candidate source of truth. Defer external destinations, Redis/BullMQ, realtime sockets, and AI remediation until evidence supports them.

## Rationale
This limits operational complexity and allows core idempotency, retry, tenant isolation, and replay safety to be measured before introducing third-party effects or AI. The proposed differentiation is a hypothesis requiring user validation.

## Consequences
Resolve repository provenance and target user before code changes. The proposed TypeScript stack may require replacing an existing Python/FastAPI application; this tradeoff is not decided. Success criteria in `GOALS.md` are targets, not measured results.
