# FlowGuard knowledge platform API

The main API is `app.main:app`. Default local mode uses SQLite and needs only the pinned `requirements-local.txt`. Start it with `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`.

Install `requirements.txt` and configure private .env values with `FLOWGUARD_MODE=integrations` in the environment to use the original MongoDB/PostgreSQL and LLM integrations. Keep actual secrets and documents out of Git.

Run `python -m unittest app.test_local flowguard.test_api -v` to validate local account management, retrieval, and the isolated webhook prototype.
