# Run FlowGuard demo

This archive contains the FastAPI API and prebuilt React dashboard. It requires Python 3.14 and internet access for the initial Python dependency installation. Node.js is unnecessary when running the archive.

Extract the archive into a writable directory and open a terminal there.

## Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn flowguard.api:app --host 127.0.0.1 --port 8000
```

## macOS or Linux

```sh
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m uvicorn flowguard.api:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Interactive API documentation is at http://127.0.0.1:8000/docs.

1. Select **Server error (503)** and run a simulation. Inspect two attempts, including the successful retry.
2. Select **Permanent failure (400)** and run a simulation. Inspect the four attempts and dead-letter status.
3. Select **Simulate destination restored before replay**, approve the replay, and verify the fifth attempt succeeds. Check the audit log. This execution cannot be replayed again.
4. Register a workflow and select **Send signed test and duplicate**. Verify that one successful execution is recorded. Use only synthetic test data.

The archive uses a public demo token and local SQLite database. Keep the service bound to localhost. It simulates delivery and requires a manual worker invocation for webhook events. The production authentication and deployment model are future work.

Source and evidence are available at https://github.com/Ayush-2302/flowguard.
