"""Exercise the extracted RAG release with isolated storage and no external services."""
import os
from pathlib import Path
import re
import sys
import tempfile
import zipfile

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="flowguard-rag-release-") as directory:
        with zipfile.ZipFile(ROOT / "dist" / "flowguard-demo.zip") as archive:
            archive.extractall(directory)
        sys.path.insert(0, directory)
        os.environ["FLOWGUARD_MODE"] = "local"
        os.environ["FLOWGUARD_LOCAL_DB"] = str(Path(directory) / "verify.sqlite3")
        from app.main import app

        with TestClient(app) as client:
            page = client.get("/")
            assert page.status_code == 200 and "FlowGuard" in page.text
            assets = re.findall(r'(?:src|href)="(/assets/[^"]+)"', page.text)
            assert assets
            for asset in assets:
                assert client.get(asset).status_code == 200, asset
            for path in ("/favicon.svg", "/indexer", "/backend", "/rag-app", "/users"):
                assert client.get(path).status_code == 200
            assert client.get("/api/mode").json()["mode"] == "local"
            first = client.post("/api/auth/register", json={"username": "reviewer", "password": "test-password"})
            assert first.status_code == 201 and first.json()["user"]["role"] == "admin"
            headers = {"Authorization": "Bearer " + first.json()["access_token"]}
            for namespace in ("mongo", "postgres"):
                response = client.post("/api/upload", files={"file": ("sample.txt", b"FlowGuard preserves document ownership.", "text/plain")}, data={"database": namespace}, headers=headers)
                assert response.status_code == 200
            collections = client.get("/api/collections", headers=headers)
            assert collections.json() == {"mongo": ["sample.txt"], "postgres": ["sample.txt"]}
            for path, body in (("/api/ask", {"question": "document ownership", "collection_name": "sample.txt"}), ("/api/pdf-query", {"query": "document ownership", "file_name": "sample.txt"})):
                response = client.post(path, json=body, headers=headers)
                assert response.status_code == 200 and response.json()["sources"][0]["metadata"]["source"] == "sample.txt"
            second = client.post("/api/auth/register", json={"username": "second-reviewer", "password": "test-password"})
            other = {"Authorization": "Bearer " + second.json()["access_token"]}
            assert client.get("/api/collections", headers=other).json() == {"mongo": [], "postgres": []}
            assert client.get("/api/admin/users", headers=other).status_code == 403
            print(f"Release smoke test passed (HTML, {len(assets)} compiled assets, routes, local mode, registration, two document workspaces, source-grounded search, tenant separation).")


if __name__ == "__main__":
    main()
