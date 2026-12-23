# FlowGuard — Codex evidence pack

Prepared on 2026-12-23 for the Build with Codex challenge. This pack attributes only observable work and links reviewers to the source, decisions, validation and limitations.

## Submission

- Public [GitHub repository](https://github.com/Ayush-2302/flowguard) with [AGENTS.md](../AGENTS.md) and [commit history](https://github.com/Ayush-2302/flowguard/commits/master). Repository visibility was verified as public through GitHub repository metadata.
- [Challenge requirements](https://www.geeksforgeeks.org/build-with-codex-access-code#challenge), checked on 2026-12-23. The submission deadline depends on the workshop date, which is unavailable in the current record.
- [Runnable release v0.1.0-demo](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo), [ZIP download](https://github.com/Ayush-2302/flowguard/releases/download/v0.1.0-demo/flowguard-demo.zip), [release instructions](../docs/runnable-release.md), and [successful validation workflow run](https://github.com/Ayush-2302/flowguard/actions/runs/51277763014).

## Problem and outcome

Failures in webhook-driven automation can be difficult to reproduce and investigate safely. FlowGuard is a local reliability console that records event attempts, demonstrates retry and dead-letter behavior, and requires explicit human approval for one replay. The current environment simulates external services and preserves a durable local history. The operator can inspect the recorded evidence without invoking real third-party destinations.

## Eight lifecycle stages

| Stage | Work and result | Evidence |
|---|---|---|
| Understand | Documented the target developer problem, trade-offs and competitor research. User demand remains a hypothesis. | [Goals](../GOALS.md), [foundation decision](../docs/decisions/0001-foundation-direction.md), commit `bf4120e` |
| Plan | Scoped a modular demo and set acceptance targets for signed ingestion, duplicates, retries and controlled replay. | [Plan](../PLANS.md), [roadmap](../ROADMAP.md), commit `622b680` |
| Design | Separated the demo API from legacy RAG code; chose SQLite local persistence, signed events, attempt history and audit records. | [Architecture](../docs/decisions/0002-demo-api-boundary.md), [security](../SECURITY.md) |
| Build | Implemented signed ingestion and the dashboard, deterministic scenarios, real execution metrics, workflow registration and approved replay. | [API](../backend/flowguard/api.py), [dashboard](../ui/src/FlowGuard.jsx), commits `3c39273` and `86f0849` |
| Test | Seven automated API tests passed, including 100 persisted executions, ten duplicate requests, ten competing workers and concurrent replay approval and a successful approved recovery. Frontend lint and build passed. | [API regression tests](../backend/flowguard/test_api.py), [submission review](submission-review.md) |
| Review | Reviewed application entry points and changed files, removed invented metrics, fixed scoping and replay limits, and verified GitHub publication. | [Findings and corrections](submission-review.md), commit `86f0849` |
| Deploy | Prepared a portable local release. The extracted archive passed an HTTP smoke test and interactive browser checks for recovery and signed duplicate suppression. A public service has not been deployed. | [Release instructions](../docs/runnable-release.md), [packager](../scripts/package_release.py), [release smoke test](../scripts/verify_release.py) |
| Automate | Added repeatable packaging, verification, API tests and a GitHub Actions workflow. All constituent commands passed locally and in hosted CI. The tag workflow published the validated archive. | [Workflow](../.github/workflows/validate.yml), [packager](../scripts/package_release.py), [smoke test](../scripts/verify_release.py) |

## Observable Codex capability use and fit

- **Repository context and persistent instructions.** Used repository documentation and AGENTS.md to constrain the local demo, scope data access and keep evidence factual.
- **Planning and code editing.** Inspected the existing API and frontend paths, then implemented corrections in their normal entry points. Preserved legacy work in the local workspace.
- **Command execution and verification.** Ran API regression tests, frontend lint and production build, release packaging and extracted release verification. Reviewed changed files with Git.
- **External source verification.** Checked the official challenge requirements and GitHub repository visibility. Verified the published commit through Git remote inspection.

## Models and reasoning-effort discipline

The available session records do not identify the selected Codex model, reasoning-effort setting, tokens, or session IDs for the historical stages. These fields are unavailable. Model and effort choices cannot be reconstructed from code, timestamps or test results. Add user-provided, observable model-setting records if available, with private information removed.

| Stage | Model | Reasoning effort | Session ID / token usage |
|---|---|---|---|
| Understand, Plan, Design | Unavailable | Unavailable | Unavailable |
| Build, Test, Review | Unavailable | Unavailable | Unavailable |
| Deploy, Automate | Unavailable | Unavailable | Unavailable |

## Release validation — 2026-12-23

Tested on Windows, Python 3.14.7, Node.js 24.18.0, npm 12.0.0. These are the observed local results.

| Command | Result |
|---|---|
| `venv/Scripts/python.exe -m unittest flowguard.test_api -v` (from `backend`) | 7 tests passed in 4.081 seconds |
| `npm run lint` (from `ui`) | Passed |
| `backend/venv/Scripts/python.exe scripts/package_release.py` | Passed; Vite built 44 modules and generated a ZIP |
| `backend/venv/Scripts/python.exe scripts/verify_release.py` | Passed; extracted HTML, two compiled assets, favicon, health, bootstrap, transient retry, dead letter, approved recovery and audit verified |

The local ZIP contains nine files, including the dashboard build, API, test code, dependency list and launch instructions. No private workspace database or environment file is included. The release smoke test uses an isolated temporary database.

## Limits and gaps

- Shared local demo identity, simulated outcomes, manual retry processing, local SQLite persistence and deterministic failure analysis. Separate production tenants, real integrations, scheduled backoff, PostgreSQL, production secret management and deployment require additional work.
- The extracted web dashboard was also exercised in Chrome at a loopback address using a fresh temporary database. A permanent failure produced four attempts, an explicitly approved simulated restoration produced a fifth successful attempt and one audit entry, and registering a test workflow followed by sending a signed duplicate produced one successful execution. The CI runner installed all dependencies successfully. Automated browser regression coverage remains pending.
- User feedback, independent security review and formal performance measurements are pending.
- Historical model and reasoning-effort metadata remain unavailable. No claim is made about model choices or scores that cannot be verified.

## Hosted release evidence

- Source release commit `65c3e64abcd9b54911bf481496d75a4c48c71fff`; tag `v0.1.0-demo`.
- [GitHub Actions run 51277763014](https://github.com/Ayush-2302/flowguard/actions/runs/51277763014) completed successfully on 2026-12-23. The validation job passed setup, clean dependency installation, API tests, frontend lint, production build, extracted-release smoke test and artifact upload.
- The publish job completed successfully, and GitHub release metadata confirmed a public, uploaded ZIP asset of 91,185 bytes. [Download the validated release](https://github.com/Ayush-2302/flowguard/releases/download/v0.1.0-demo/flowguard-demo.zip).
