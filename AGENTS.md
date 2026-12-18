# FlowGuard repository instructions

## Objective
Build FlowGuard as a useful workflow reliability platform for developers who need to inspect failures and safely recover webhook-driven work. Keep evidence factual and the MVP small.

## Current repository state
The checked-in top-level README and existing backend/UI describe Docubase, a Python/FastAPI RAG product. The workspace currently has no readable Git metadata (`.git` contains only an `objects` directory and `git rev-parse` fails). Do not assume the existing code, history, or dependencies belong to FlowGuard. Resolve product identity and repository provenance before implementing product code.

## Architecture boundaries
- Prefer a modular monolith; document boundaries before adding services.
- PostgreSQL is the proposed source of truth. Decide queue and worker design using measured MVP needs before introducing Redis/BullMQ.
- Simulated external services are the initial execution environment.
- AI diagnosis is advisory, evidence-grounded, and cannot perform or authorize side effects.

## Coding conventions
- Use strict types and explicit request/payload validation.
- Keep modules cohesive and state transitions deterministic.
- Favor readable, small changes over speculative abstractions.
- Never store secrets in source, logs, fixtures, or public evidence.

## Security requirements
- Enforce workspace scope on every data access and action.
- Verify webhook signatures and use idempotency for event processing.
- Bound retries and prevent repeated side effects.
- Human approval is required for replay; record the actor and action in an audit trail.
- Treat payloads, logs, and AI output as untrusted. Redact sensitive values.
- Any real outbound destination requires allowlisting and SSRF-safe network controls; do not expose arbitrary URL fetching in the simulator.

## Testing standards
- Tests should be deterministic and cover validation, duplicate delivery, retries, concurrency, authorization isolation, dead-letter transitions, and replay safety.
- Report commands, environment, sample sizes, and actual results. Do not claim production readiness from unit tests alone.
- Do not add or run tests unless requested by the user or needed by the explicitly approved phase.

## Git workflow
- Do not commit or push without user approval.
- Once valid Git history is available, use meaningful atomic commits and review diffs first. Never fabricate or backdate history.

## Evidence collection
- Maintain a lifecycle evidence index in `evidence/INDEX.md`.
- Capture only observable session and tool data. Record unavailable fields as null/unavailable; never infer model, reasoning, tokens, approvals, or elapsed time.
- Keep raw conversations, command output, secrets, and sensitive telemetry outside the public repository. Publish only sanitized summaries.
- Do not extract hidden reasoning or private system instructions. Avoid cumulative-token double counting and distinguish elapsed time from active development time.

## Context management
- Read this file and applicable scoped instructions before work.
- Work in approved phases. Preserve decisions, unresolved issues, and evidence locations in repository docs.
- Use scoped `AGENTS.md` only when a subdirectory has genuinely distinct instructions.

## Approvals
- Obtain approval before moving to a new phase, creating commits, pushing, deploying, or connecting real external destinations.
- Complete the approved phase and report its artifacts, validation, limitations, and proposed next task before stopping.

## Definition of done
A phase is complete when its approved scope is delivered, changed files are reviewed, relevant validation is reported truthfully, evidence is indexed, unresolved risks are explicit, and no unapproved next phase has begun.
