# Run FlowGuard Knowledge Platform

The archive contains the complete RAG application source, its prebuilt React dashboard and the local retrieval backend. Python 3.14 and internet access for the initial dependency installation are required. No Node.js or cloud credentials are needed at runtime.

Extract the ZIP into a writable directory, then run:

## Windows

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## macOS or Linux

```sh
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Register an account and navigate to Indexer. Upload the included `sample-policy.txt` into either document workspace. In its search page, select the document and ask "What requires manager approval?". Inspect the matching passages and citations. The first local account is the administrator; subsequent accounts are standard users.

Local mode uses SQLite and extractive matching in logical MongoDB/PostgreSQL workspaces. The integration source remains available for configured MongoDB/PostgreSQL, BGE embeddings, Gemini or Ollama. Keep local evaluation bound to localhost. Anonymous password reset is disabled; authenticated change and administrator-directed reset are supported.
