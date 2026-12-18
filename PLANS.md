# Development plan

Lifecycle labels are provisional until the competition workshop's official lifecycle is supplied: Understand, Plan, Design, Build, Test, Review, Deploy, Automate.

## Phase 1 — Understand (completed as read-only discovery)
- Finding: existing repository presents as Docubase; FlowGuard provenance is unresolved.
- Competitors include durable-execution platforms and webhook delivery/monitoring services.
- No implementation or market claims beyond verified product documentation.
- Evidence limitations: local Codex index and databases exist, but detailed schemas/coverage were not yet established.

## Proposed 30-day sequence
1. Days 1–3: resolve repository identity, Git provenance, target user, workshop lifecycle, stack decision; validate user problem.
2. Days 4–6: architecture, threat model, state machine, data model, measurable test plan.
3. Days 7–14: ingestion, validation, idempotency, simulator, worker, attempts and retry behavior.
4. Days 15–20: dead-letter queue, approved replay, audit, workspace isolation and concurrency validation.
5. Days 21–25: execution dashboard/timeline, accessible responsive UX, end-to-end demo.
6. Days 26–30: security review, deterministic benchmarks, documentation, CI and demo rehearsal.

## Proposed phase gates
Each phase needs an explicit user-approved scope, measurable acceptance criteria, validation report, reviewed diff, evidence index entry, limitations, and next-task proposal. No phase should be silently started as part of another.

## Stack decision pending
The proposed React/Vite/TypeScript + Express + PostgreSQL/Prisma stack is coherent, but replacing the existing Python backend has a migration cost. Decide after repository provenance inspection. Start with a modular monolith. Defer Redis/BullMQ and Socket.IO until requirements and measurements justify them. Select OpenAI diagnosis only after the deterministic core is stable and costs/privacy controls are scoped.
