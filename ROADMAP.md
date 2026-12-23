# FlowGuard roadmap to January 10, 2027

The original internal submission target was January 10, 2027. On December 23, 2026, the user moved submission preparation to that day. The challenge deadline is one month from the workshop date; the workshop date remains unavailable. No work should be backdated to fit the plan; dates below describe intended sequencing only.

## Current implementation snapshot
- **Understand:** initial product and competitor research documented; validate target users; official challenge deliverables have been checked.
- **Plan:** draft scope, risks and evidence instructions exist; implementation architecture is being made concrete.
- **Design:** initial direction is modular monolith, signed ingestion, durable event records, idempotency and approved replay. Detailed schema/API/security decisions remain.
- **Build:** a React dashboard prototype and a SQLite-backed FastAPI demo API exist. This is not complete authentication, a production queue, or PostgreSQL persistence.
- **Test/Review:** seven automated API tests, frontend lint, and build passed on 2026-12-23. See the evidence index. Interactive browser recovery and signed duplicate scenarios passed. Public deployment remains pending. The runnable archive passed locally and in hosted CI; GitHub release v0.1.0-demo was published.

## Remaining sequence
1. Confirm official deadline/submission format and workshop lifecycle; establish repository author and remote facts.
2. Replace shared demo token with secure workspace-scoped auth; add tenant isolation and secret handling.
3. Complete event state machine and retry scheduling; implement deterministic transient/permanent failure cases and audit-safe replay.
4. Decide PostgreSQL migration and worker scheduling. Keep SQLite only for local demo unless persistence/deployment needs are explicitly accepted.
5. Add deterministic unit, API, concurrency, isolation and browser coverage; capture actual results and benchmark environment.
6. Review security, accessibility and complete diff; fix findings.
7. Deploy a reproducible demo only after release gates; prepare demo script and sanitized evidence pack.
8. Reserve Jan 9 for final review and submit Jan 10 if the required checks pass.

## Go/no-go criteria
The demo must prove signed ingestion, duplicate suppression, retry/dead-letter behavior, workspace isolation, authorized audited replay, and execution history end to end. Any unimplemented criterion must be clearly disclosed in the submission; do not claim production readiness from the local demo.
