# FlowGuard

FlowGuard is a knowledge reliability platform for developers and teams. It lets users upload documents, search their private knowledge bases, inspect source-grounded answers, and administer accounts. The application is white-labelled from the owner's existing Docubase RAG project, with all original application source retained.

## Run the competition release

Download the [runnable release](https://github.com/Ayush-2302/flowguard/releases/tag/v0.2.0-rag) and extract `flowguard-demo.zip`. From the extracted folder:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Register your first account (local administrator), upload a synthetic TXT/PDF/CSV/HTML/DOCX/XLSX document, select the corresponding MongoDB or PostgreSQL search view, and ask a question. Local mode uses SQLite-backed logical workspaces and extractive retrieval, with no external services or API keys required. The sidebar identifies the active mode. Full integration mode uses the original vector retrieval and LLM pipeline.

See [release details](docs/runnable-release.md), [submission guide](docs/submission.md), and [Codex evidence pack](evidence/CODEX-EVIDENCE-PACK.md).

## Develop from source

API (from `backend/`):

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-local.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Dashboard (from `ui/`):

```powershell
npm ci
npm run dev
```

Open http://localhost:5173. The local API is proxied through Vite. The default release uses local mode and a randomly generated session signing key each process start. Restarting requires signing in again; documents remain in the local SQLite store.

## Original RAG integrations

The complete MongoDB, PostgreSQL/pgvector, BGE embeddings, Gemini and Ollama integration source is included under `backend/app`. To run with configured services, install `backend/requirements.txt` instead of the lightweight local requirements, configure your own private backend .env using the sanitized template, and set the process environment `FLOWGUARD_MODE=integrations` before starting the API. A configured JWT signing secret is required. Integration mode needs external service credentials and possibly model downloads, and has not been validated against live services in this submission review.

## Validation and evidence

```powershell
cd backend
.\venv\Scripts\python.exe -m unittest app.test_local flowguard.test_api -v
cd ../ui
npm run lint
npm run build
```

From the root, `backend/venv/Scripts/python.exe scripts/package_release.py` builds the ZIP and `backend/venv/Scripts/python.exe scripts/verify_release.py` tests the extracted release. The [GitHub Actions workflow](.github/workflows/validate.yml) runs these checks and publishes tagged releases.

The earlier webhook reliability prototype is preserved in `backend/flowguard`, `ui/src/FlowGuard.jsx` and the [historical v0.1.0-demo release](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo). The main application is the RAG product.

## Scope

The default product release is for local evaluation. Local search retrieves relevant passages deterministically and provides source references. Live generative answers require configured integrations. Real credentials, private documents, databases, and environment files are excluded from the repository and release. Production deployment and live integration validation remain future work.
