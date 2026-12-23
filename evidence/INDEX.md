# Lifecycle evidence index

This index links only observable work. IDs, model settings, token counts, and elapsed-time metadata are unavailable unless recorded explicitly by the environment. No estimates or reconstructed historical data are included. Raw conversations, secrets, and sensitive command output remain private.

| Stage | Date | Session/turn and model | Commit | Artifacts | Validation evidence | Limits/status |
|---|---|---|---|---|---|---|
| Understand | 2026-12-18 | unavailable | `bf4120e` | `GOALS.md`, `PLANS.md`, `docs/decisions/0001-foundation-direction.md` | Verified competitor product docs in the research session | No user interviews; lifecycle labels and competition rules unconfirmed |
| Build | 2026-12-18 to 2026-12-21 | session ID, turn ID, model, effort, tokens unavailable | `3c39273` | `backend/flowguard/api.py`, `ui/src/FlowGuard.jsx`, `ui/src/api/flowguard.js`, `docs/decisions/0002-demo-api-boundary.md` | `backend/venv/Scripts/python.exe -m py_compile backend/flowguard/api.py`; local API smoke requests to `/health`, demo bootstrap, simulator, worker and executions; `ui/npm run build` | SQLite/local demo token; single shared identity; manual worker; initial stage only; no production claims |

## Evidence rules

- Session-derived values must come from observable records; missing values stay unavailable.
- Keep cumulative and per-turn token records distinct to prevent double counting.
- Wall-clock elapsed time is not active development time.
- Link each future stage to actual commits, commands, test outputs and review findings.
- Never collect hidden reasoning or private system instructions.

## Competition submission review (2026-12-23)

| Stage | Status | Artifacts |
|---|---|---|
| Build | Connected demo UI; scoped demo operator; transactional duplicate suppression; one approved replay; signed ingestion | [API](../backend/flowguard/api.py), [dashboard](../ui/src/FlowGuard.jsx), [run instructions](../README.md) |
| Test | Six automated API tests passed, frontend lint and production build passed | [API tests](../backend/flowguard/test_api.py), [validation and review](submission-review.md) |
| Review | Submission blockers corrected; limitations recorded | [Review findings](submission-review.md) |
| Deploy / Automate | Pending | Local reproducible run instructions; no deployment or CI claims |

Session IDs, turn IDs, model settings, token counts and active development time are unavailable.

## Build with Codex submission deliverables

- [Codex evidence pack](CODEX-EVIDENCE-PACK.md) — eight-stage coverage, observed capability use, model metadata availability, and limitations.
- [Runnable release](../docs/runnable-release.md) — packaged dashboard and API, validated with the extracted archive smoke test and interactive browser checks.
- [Automation workflow](../.github/workflows/validate.yml) — API tests, lint, build, release verification and artifact upload. Local commands have passed; a tagged release workflow publishes the validated archive. The tagged [workflow run](https://github.com/Ayush-2302/flowguard/actions/runs/51277763014) succeeded and published [v0.1.0-demo](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo).
