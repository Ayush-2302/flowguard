# FlowGuard

FlowGuard is a workflow reliability console for developers who need to investigate webhook failures and rehearse recovery safely. It includes a React dashboard, a FastAPI API, and a durable local SQLite event store.

## Try the demo

For the Build with Codex submission, see the [evidence pack](evidence/CODEX-EVIDENCE-PACK.md) and [submission guide](docs/submission.md). Download the prebuilt dashboard and API from the [v0.1.0-demo release](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo). Follow the [runnable release instructions](docs/runnable-release.md) to run the archive locally with Python.

Prerequisites: Python 3.14 (tested), Node.js 24 (tested), and npm. From the repository root, in separate terminals:

**API**

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r flowguard/requirements.txt
.\venv\Scripts\python.exe -m uvicorn flowguard.api:app --host 127.0.0.1 --port 8000
```

**Dashboard**

```powershell
cd ui
npm ci
npm run dev
```

Open http://localhost:5173. The API starts with an empty database and the dashboard registers three demo workflows automatically.

1. Select **Server error (503)** and run a simulation. Inspect the event to see a failed attempt followed by a successful retry.
2. Select **Permanent failure (400)** and run a simulation. The event moves to dead letter after four attempts.
3. Inspect the execution, select **Simulate destination restored before replay** and approve one replay. Watch the recorded fifth attempt succeed and review the audit log. Without the recovery option, a permanent simulated failure remains failed. Replay approval cannot be repeated for the execution.
4. Register a workflow and select **Send signed test and duplicate** to see HMAC verification, duplicate suppression and one successful execution. The registration also provides an endpoint and signing secret for local API tests.

See [demo API and review evidence](evidence/INDEX.md).

## API

Open http://127.0.0.1:8000/docs for interactive API documentation. Protected routes require the local demo bearer token (`local-demo-token-change-me`). The demo token and identity apply only to the demo workspace. Override the token through `FLOWGUARD_ADMIN_TOKEN` and `VITE_FLOWGUARD_TOKEN` together for a local run. Override the SQLite path with `FLOWGUARD_DB`.

- `GET /health`
- `POST /api/demo/bootstrap`
- `POST /api/demo/simulate?scenario=server_error`
- `POST /api/worker/run` with `{}` or `{"event_id":"..."}`
- `GET /api/executions` and `GET /api/executions/{id}`
- `POST /api/executions/{id}/replay` with `{"approve":true}` (optionally `simulate_recovery: true` for demo recovery)
- `GET /api/audit`
- `GET /api/workflows` and `POST /api/workflows`
- `POST /api/webhooks/{workflow_id}/events` with JSON, `Idempotency-Key`, and `X-FlowGuard-Signature`

Send a JSON body with `source`, an object-valued `payload`, and an optional `simulate` scenario. Compute the signature as `sha256=<hex HMAC-SHA256 of the exact request bytes>` using the generated workflow secret. The simulator stores only the scenario from the webhook body. Use synthetic source names and idempotency keys.

## Validation

```powershell
cd backend
.\venv\Scripts\python.exe -m unittest flowguard.test_api -v
cd ../ui
npm run lint
npm run build
```

To build and verify the runnable ZIP after installing the dependencies above, from the repository root:

```powershell
.\backend\venv\Scripts\python.exe scripts/package_release.py
.\backend\venv\Scripts\python.exe scripts/verify_release.py
```

The generated archive is `dist/flowguard-demo.zip`.

## Scope and limitations

This is a local competition demo. All deliveries are simulated. The API has a single shared operator identity and a manually triggered worker; retries occur on worker invocations and have no scheduled backoff. SQLite is local persistence. The dashboard reports the latest 500 execution records, and failure analysis uses deterministic response evidence. Production authentication, multi-tenant identity management, scheduling, real integrations, secret management, deployment hardening and browser automation remain future work.

See [goals](GOALS.md), [security](SECURITY.md), and [architecture decisions](docs/decisions/0002-demo-api-boundary.md). The legacy Docubase files in the original development workspace are outside the published FlowGuard application.
