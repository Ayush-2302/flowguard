# Lifecycle evidence index

This index links only observable work. IDs, model settings, token counts, and elapsed-time metadata are unavailable unless recorded explicitly by the environment. No estimates or reconstructed historical data are included. Raw conversations, secrets, and sensitive command output remain private.

| Stage | Date | Session/turn and model | Commit | Artifacts | Validation evidence | Limits/status |
|---|---|---|---|---|---|---|
| Understand | 2026-12-18 | unavailable | `bf4120e` | `GOALS.md`, `PLANS.md`, `docs/decisions/0001-foundation-direction.md` | Verified competitor product docs in the research session | No user interviews; lifecycle labels and competition rules unconfirmed |
| Build | 2026-12-18 to 2026-12-21 | session ID, turn ID, model, effort, tokens unavailable | pending this work | `backend/flowguard/api.py`, `ui/src/FlowGuard.jsx`, `ui/src/api/flowguard.js`, `docs/decisions/0002-demo-api-boundary.md` | `backend/venv/Scripts/python.exe -m py_compile backend/flowguard/api.py`; local API smoke requests to `/health`, demo bootstrap, simulator, worker and executions; `ui/npm run build` | SQLite/local demo token; single shared identity; manual worker; no automated tests; no production claims |

## Evidence rules

- Session-derived values must come from observable records; missing values stay unavailable.
- Keep cumulative and per-turn token records distinct to prevent double counting.
- Wall-clock elapsed time is not active development time.
- Link each future stage to actual commits, commands, test outputs and review findings.
- Never collect hidden reasoning or private system instructions.
