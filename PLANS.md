# FlowGuard development plan

**Original internal target submission date: 2027-01-10.** Submission preparation moved to 2026-12-23 at the user's request. The January 13 deadline in the planning brief is unverified. Confirm actual competition requirements and official lifecycle labels. Do not backdate work to fit the schedule.

## Stage map and current evidence

| Stage | Objective and gate | Status |
|---|---|---|
| Understand | Confirm user problem, alternatives, submission rules, repo provenance | Initial research documented; challenge deliverables verified; user validation pending |
| Plan | Bound MVP, risks, criteria, dates | Draft completed; target date Jan 10 |
| Design | State machine, schema, APIs, auth/threat model, deployment | Initial API/schema code exists; formal decisions incomplete |
| Build | Ingestion, idempotency, attempts, retry, DLQ, replay, UI | Local SQLite demo API and connected React dashboard delivered |
| Test | Deterministic unit/API/concurrency/security/browser validation | Seven API regression tests passed; browser recovery and signed duplicate scenarios passed |
| Review | Independent code/security review and finding resolution | Submission code and interactive browser review completed; independent review pending |
| Deploy | Reproducible environment and safe demo | Runnable local release packaged and smoke-tested; no public deployment |
| Automate | CI, validation/evidence collection | Packaging and verification scripts passed locally; hosted CI run pending |

## Remaining schedule to Jan 10
1. Confirm official submission rules, workshop lifecycle, and user feedback.
2. Implement secure workspace authentication and isolation; remove public shared-token assumptions.
3. Finish retry scheduling, worker lifecycle, replay semantics, and deterministic scenarios.
4. Decide PostgreSQL migration and durable worker strategy; document any SQLite-only demo limitation.
5. Connect all UI data to API and remove invented/mock metric claims.
6. Add API, concurrency, tenant isolation, signature, replay, and browser validation.
7. Review security, accessibility, and all diffs; fix issues.
8. Deploy a reproducible demo only when release gates pass.
9. Jan 9 final review; submit Jan 10 if acceptance criteria pass.

## Phase gate
Record scope, actual commands/results, files, decisions, limitations, approvals, and evidence links. No commits or pushes without explicit user approval. The final competition submission push was explicitly authorized on 2026-12-23.
