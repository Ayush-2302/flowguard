"""Exercise the extracted release rather than importing workspace source."""

import os
from pathlib import Path
import re
import sys
import tempfile
import zipfile

from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="flowguard-release-") as directory:
        with zipfile.ZipFile(ROOT / "dist" / "flowguard-demo.zip") as archive:
            archive.extractall(directory)

        sys.path.insert(0, directory)
        os.environ["FLOWGUARD_DB"] = str(Path(directory) / "verify.sqlite3")
        os.environ["FLOWGUARD_ADMIN_TOKEN"] = "local-demo-token-change-me"
        from flowguard.api import app

        headers = {"Authorization": "Bearer local-demo-token-change-me"}
        with TestClient(app) as client:
            page = client.get("/")
            assert page.status_code == 200 and "FlowGuard" in page.text
            assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', page.text)
            assert assets, "No compiled dashboard assets found"
            for asset in assets:
                assert client.get(asset).status_code == 200, asset
            assert client.get("/favicon.svg").status_code == 200
            assert client.get("/health").json()["ok"] is True
            assert client.post("/api/demo/bootstrap", headers=headers).status_code == 200
            result = client.post("/api/demo/simulate?scenario=server_error", headers=headers)
            assert result.status_code == 200
            event_id = result.json()["id"]
            for state in ("retrying", "succeeded"):
                response = client.post("/api/worker/run", json={"event_id": event_id}, headers=headers)
                assert response.status_code == 200 and response.json()["status"] == state
            details = client.get(f"/api/executions/{event_id}", headers=headers).json()
            assert len(details["attempts"]) == 2
            result = client.post("/api/demo/simulate?scenario=permanent_error", headers=headers)
            assert result.status_code == 200
            failed_id = result.json()["id"]
            for _ in range(4):
                response = client.post("/api/worker/run", json={"event_id": failed_id}, headers=headers)
                assert response.status_code == 200
            assert response.json()["status"] == "dead_lettered"
            approval = client.post(f"/api/executions/{failed_id}/replay", json={"approve": True, "simulate_recovery": True}, headers=headers)
            assert approval.status_code == 200
            response = client.post("/api/worker/run", json={"event_id": failed_id}, headers=headers)
            assert response.json()["status"] == "succeeded"
            assert client.get("/api/audit", headers=headers).json()[0]["action"] == "replay_approved_after_simulated_recovery"
            print(f"Release smoke test passed (HTML, {len(assets)} compiled assets, favicon, health, retry, dead letter, approved recovery, audit).")


if __name__ == "__main__":
    main()
