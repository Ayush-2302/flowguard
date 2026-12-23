# FlowGuard - Codex Evidence Pack

**Project:** FlowGuard Knowledge Reliability Platform
**Challenge:** Build with Codex
**Evidence date:** 2026-12-23
**Workshop date:** 2026-12-13 (prefilled in the official form)
**Deadline:** one month from workshop attendance (2027-01-13 if the displayed attendance date is correct).

## Project and provenance

FlowGuard is a white-labelled version of the owner's existing multi-database Docubase RAG application from `try_rag`, including the source repository's commit `7ac545d` (2026-09-27) and existing local authentication/UI changes. On 2026-12-23 the user clarified that the competition product should be that application. The earlier webhook failure simulator was preserved in the repository and [v0.1.0-demo](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo), but is not the main submission product.

The original application provides registration/login, administrative role management, document ingestion, MongoDB and PostgreSQL/pgvector retrieval, BGE embeddings and configurable Gemini/Ollama generation. The Codex white-label work restores those source entry points, changes the branding, adds a credential-free SQLite local mode with extractive retrieval, and improves the authenticated document and account boundaries. The original try_rag directory was read only. The official submission form requires a new project starting within the one-month challenge window. The prior source predates the workshop; the white-label adaptation, new local mode, hardening, packaging and validation are the work performed in the challenge window. Eligibility of the prior-source adaptation has not been confirmed by the organizers.

- [Public GitHub repository](https://github.com/Ayush-2302/flowguard)
- [AGENTS.md](../AGENTS.md) and [commit history](https://github.com/Ayush-2302/flowguard/commits/master)
- [Official challenge requirements](https://www.geeksforgeeks.org/build-with-codex-access-code#challenge)
- [Runnable release downloads](https://github.com/Ayush-2302/flowguard/releases/tag/v0.2.0-rag)
- [Submission guide](../docs/submission.md)

## Eight lifecycle stages

| Stage | Observable work | Evidence |
|---|---|---|
| Understand | Reviewed the user's RAG product, source repository, authentication and retrieval routes; corrected project scope per user direction. | [Goals](../GOALS.md), [direction decision](../docs/decisions/0003-rag-product-direction.md) |
| Plan | Preserve original source, white-label product, offer local reproducible release without credentials, keep historical prototype. Design separates SQLite-backed evaluation from configured MongoDB/PostgreSQL and LLM integrations. | [Plan](../PLANS.md), [roadmap](../ROADMAP.md), [direction decision](../docs/decisions/0003-rag-product-direction.md) |
| Build | Restored the owner's application frontend and backend, rebranded UI and API, added local user store and document retrieval, retained original integrations. | [UI](../ui/src/App.jsx), [local storage](../backend/app/database/local_store.py), [local routes](../backend/app/api/local_routes.py), [integration routes](../backend/app/api/routes.py) |
| Test | Eleven automated tests passed locally (four primary RAG regression tests and seven preserved webhook tests), lint and build passed, extracted release smoke test passed. | [RAG tests](../backend/app/test_local.py), [release verification](../scripts/verify_release.py) |
| Review | Reviewed 105 original application source files, excluding credentials and private data; resolved styling omission, unsafe anonymous reset, username regex, file-path and ownership issues. Chrome verified branded dashboard and first-account registration/admin navigation. | [Security notes](../SECURITY.md), [auth service](../backend/app/services/auth.py), [local routes](../backend/app/api/local_routes.py) |
| Document | Created launch instructions, source provenance, architecture and security documentation, sanitized eight-stage evidence pack and sample document. | [README](../README.md), [submission guide](../docs/submission.md), [security](../SECURITY.md) |
| Ship | Built a runnable ZIP with the complete app source, prebuilt dashboard, sample data and lightweight dependencies. The local release smoke test passed. No public service deployed. | [Run guide](../docs/runnable-release.md), [packager](../scripts/package_release.py) |
| Automate | Preserved and updated GitHub Actions to execute both API suites, lint, build, smoke test and publish tagged releases. Local constituent checks passed; the corrected tagged workflow passed and published the runnable ZIP. | [Workflow](../.github/workflows/validate.yml) |

## Capability fit

- Repository inspection and persistent instructions: inspected existing source, Git state, app entry points and source provenance while keeping the original project intact.
- Code editing and implementation: restored the full RAG application and adapted its normal authentication and document APIs. Added local evaluation mode, scoped retrieval, and safe file handling.
- Deterministic command execution: ran tests, lint, packaged builds and extracted archive checks.
- Browser validation: observed a styling omission caused by earlier local exclusions, fixed CSS source scanning, inspected the styled RAG dashboard, registered a synthetic test account and confirmed administrator navigation.
- Publication and evidence: verified public repository visibility, prepared release automation, wrote documentation and retained the prior prototype's evidence.

## Model and reasoning effort

Selected model, reasoning effort, per-turn token usage, session IDs, raw conversation history and active development time are unavailable in the observable records. These fields have not been inferred. Historical work from the owner's source is identified as pre-existing; the correction and validation are dated 2026-12-23. Sanitized summaries are used instead of private conversations or hidden reasoning.

## Validation results (Windows)

Python 3.14.7, Node.js 24.18.0, npm 12.0.0. Local results:

| Check | Result |
|---|---|
| `python -m unittest app.test_local flowguard.test_api -v` | 11 passed in 8.910 seconds; 4 primary RAG and 7 historical prototype tests |
| `npm run lint` | 0 errors, 3 Fast Refresh warnings in existing component exports |
| `scripts/package_release.py` | Passed, 97 Vite modules; chunk-size advisory for bundled icons |
| `scripts/verify_release.py` | Passed; loaded HTML, three assets, app routes, registration, both document workspaces, source-grounded search, user isolation |
| Browser | Chrome displayed corrected styles, new brand and local-mode notice; synthetic first registration succeeded and admin navigation appeared |

The primary tests cover login and case-insensitive identity, rejected regex login, unauthorized password reset, authenticated password change, role-scoped administration, deactivated-account denial, document isolation, upload validation and grounded matching in both logical workspaces.

## Limits

Local mode uses actual persisted accounts/documents in SQLite and deterministic extractive retrieval, not a cloud LLM. The full integration code remains supplied, but live MongoDB/PostgreSQL/LLM services were not connected or tested during the corrected submission work. Production deployment, verified email recovery, rate limiting, real-user feedback, independent security assessment and systematic retrieval quality benchmarks are pending.

## Corrected hosted release evidence

- Release source commit `77d7153`; tag `v0.2.0-rag`.
- [GitHub Actions run 51281486851](https://github.com/Ayush-2302/flowguard/actions/runs/51281486851) passed clean installation, both regression suites, lint, production build, extracted-release verification and artifact upload. The publish job passed.
- GitHub metadata confirmed publication on 2026-12-23 and an uploaded ZIP of 241,814 bytes. [Download the validated RAG release](https://github.com/Ayush-2302/flowguard/releases/download/v0.2.0-rag/flowguard-demo.zip).
