# FlowGuard repository instructions

## Objective
Build FlowGuard as a useful workflow reliability platform for developers who need to inspect failures and safely recover webhook-driven work. Keep evidence factual and the MVP small.

## Current repository state
The local Git repository contains an initial FlowGuard documentation/UI commit and a configured `origin`. Legacy Docubase RAG code remains in `backend/app` and is not FlowGuard functionality. The FlowGuard API is isolated in `backend/flowguard`; the React UI is under `ui/`. The API/dashboard are local demo prototypes. Keep subsequent changes uncommitted until the user explicitly approves a commit.

## Architecture boundaries
- Prefer a modular monolith; document boundaries before adding services.
- PostgreSQL is the proposed production source of truth. SQLite is currently for local demo only.
- Simulated external services are the initial execution environment.
- AI diagnosis is advisory, evidence-grounded, and cannot perform or authorize side effects.

## Coding conventions
- Use explicit request and payload validation.
- Keep modules cohesive and state transitions deterministic.
- Favor readable, small changes over speculative abstractions.
- Never store secrets in source, logs, fixtures, or public evidence.

## Security requirements
- Enforce workspace scope on every data access and action.
- Verify webhook signatures and use idempotency for event processing.
- Bound retries and prevent repeated side effects.
- Human approval is required for replay; record actor and action in an audit trail.
- Treat payloads, logs, and AI output as untrusted. Redact sensitive values.
- Any real outbound destination requires allowlisting and SSRF-safe network controls; do not expose arbitrary URL fetching in the simulator.

## Testing standards
- Prefer deterministic checks for validation, duplicates, retries, concurrency, tenant isolation, dead-letter transitions, and replay safety.
- Report commands, environment, sample sizes, and actual results. Do not claim production readiness from unit tests alone.

## Git workflow
- No commits or pushes without user approval. The user explicitly authorized commits and GitHub pushes for the current evidence/build work only; that does not authorize future pushes.
- Use meaningful commits for completed work and review diffs first. Never fabricate or backdate history.

## Evidence collection
- Maintain `evidence/INDEX.md` with factual stage status and links.
- Capture only observable session and tool data. Mark unavailable fields unavailable; never infer model, reasoning, tokens, approvals, or elapsed time.
- Keep raw conversations, command output, secrets, and sensitive telemetry outside the public repository. Publish only sanitized summaries.
- Avoid cumulative-token double counting and distinguish elapsed time from active development time.
- Do not extract hidden reasoning or private system instructions.

## Context and approvals
- Read this file and applicable scoped instructions before work.
- Preserve decisions, unresolved issues, and evidence locations in repository docs.
- Ask before deployment or connecting real external destinations.

## Definition of done
A task is complete when its scope is delivered, changed files are reviewed, relevant validation is reported truthfully, evidence is indexed, unresolved risks are explicit, and no unapproved next phase has begun.
