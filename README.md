# FlowGuard

FlowGuard helps teams investigate webhook workflow failures and recover them deliberately. The repository now contains a React dashboard prototype and an isolated FastAPI demo API. The API uses local SQLite for durable demo event, attempt and audit records, signed webhook ingestion, idempotency, a deterministic simulator, and approval-gated replay.

## Current status

This is a local demo foundation, not a production service. The dashboard uses a demo bearer token and single demo workspace. The API runs on SQLite; workspace authentication/authorization, PostgreSQL migrations, background scheduling, rate limiting, secret rotation, deployment hardening, and automated test coverage remain before production use. Legacy Docubase code is retained under `backend/app` but is not part of the FlowGuard API.

## Run locally

1. Start the API from `backend/` using the existing environment: `venv/Scripts/activate` on Windows, then `uvicorn flowguard.api:app --reload --port 8000`.
2. Start the dashboard from `ui/`: `npm run dev`.
3. Open the Vite URL. The dashboard connects to `http://localhost:8000`; override with `VITE_API_URL` if needed.

The local demo token is `local-demo-token-change-me`. This token is public demo configuration and must not be used for a shared or production deployment. The API stores its SQLite database in `backend/flowguard/flowguard.sqlite3` by default. Override with `FLOWGUARD_DB`.

## Demo API

- `GET /health`
- `POST /api/demo/bootstrap` (Bearer token): create demo workflows if absent
- `POST /api/demo/simulate?scenario=server_error` (Bearer token): create a deterministic event
- `POST /api/worker/run` (Bearer token): process the next queued execution
- `GET /api/executions` and `GET /api/executions/{id}` (Bearer token)
- `POST /api/executions/{id}/replay` (Bearer token, body `{"approve":true}`)
- `GET /api/audit` (Bearer token)
- `POST /api/workflows` (Bearer token), `POST /api/webhooks/{workflow_id}/events` (HMAC SHA-256 signature and `Idempotency-Key` required)

Webhook signature format: `X-FlowGuard-Signature: sha256=<hex HMAC-SHA256 of the exact request body>`. No arbitrary network destination is called by the simulator.

See `GOALS.md`, `PLANS.md`, `SECURITY.md`, and `docs/decisions/0001-foundation-direction.md` for scope, risks, and next steps. No claims of production readiness or measured reliability are made.
