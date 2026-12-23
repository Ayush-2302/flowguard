import hashlib
import hmac
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient
from flowguard import api


class FlowGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.previous_db = api.DB_PATH
        self.addCleanup(setattr, api, "DB_PATH", self.previous_db)
        api.DB_PATH = Path(self.tmp.name) / "test.sqlite3"
        api.init()
        self.client = TestClient(api.app)
        self.addCleanup(self.client.close)
        self.headers = {"Authorization": f"Bearer {api.TOKEN}"}
        self.assertEqual(self.post("/api/demo/bootstrap").status_code, 200)

    def post(self, path, body=None):
        return self.client.post(path, json=body, headers=self.headers)

    def get(self, path):
        return self.client.get(path, headers=self.headers)

    def register(self):
        response = self.post("/api/workflows", {"name": "Test workflow", "trigger": "test.event"})
        self.assertEqual(response.status_code, 201)
        return response.json()

    def submit(self, workflow, key="test-key", body=None, signature=None):
        raw = json.dumps(body if body is not None else {"source": "test.event", "payload": {"password": "synthetic-private-value"}}).encode()
        digest = hmac.new(workflow["signing_secret"].encode(), raw, hashlib.sha256).hexdigest()
        return self.client.post(
            f"/api/webhooks/{workflow['id']}/events",
            content=raw,
            headers={"Content-Type": "application/json", "Idempotency-Key": key,
                     "X-FlowGuard-Signature": signature if signature is not None else "sha256=" + digest},
        )

    def simulate(self, scenario):
        response = self.post("/api/demo/simulate?scenario=" + scenario)
        self.assertEqual(response.status_code, 200)
        return response.json()["id"]

    def run_event(self, event_id):
        response = self.post("/api/worker/run", {"event_id": event_id})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_validation_and_auth(self):
        wf = self.register()
        self.assertEqual(self.client.get("/api/executions").status_code, 401)
        self.assertEqual(self.submit(wf, signature="invalid").status_code, 401)
        self.assertEqual(self.submit(wf, body={"source": "x", "payload": []}).status_code, 422)
        self.assertEqual(self.submit(wf, key="").status_code, 400)
        self.assertEqual(self.client.post(f"/api/webhooks/{wf['id']}/events", content="x").status_code, 415)
        self.assertEqual(self.submit(wf, body={"source": "x", "payload": {"x": "x" * 256001}}).status_code, 413)
        self.assertEqual(self.get("/api/executions").json(), [])

    def test_concurrent_duplicate_delivery(self):
        wf = self.register()
        with ThreadPoolExecutor(max_workers=10) as pool:
            responses = list(pool.map(lambda _: self.submit(wf), range(10)))
        self.assertTrue(all(r.status_code == 202 for r in responses))
        records = [r.json() for r in responses]
        self.assertEqual(len({r["id"] for r in records}), 1)
        self.assertEqual(sum(not r["duplicate"] for r in records), 1)
        rows = self.get("/api/executions").json()
        self.assertEqual(len(rows), 1)
        self.assertNotIn("payload", rows[0])
        self.assertNotIn("idem_key", rows[0])
        with api.conn() as connection:
            self.assertNotIn("synthetic-private-value", connection.execute("SELECT payload FROM events").fetchone()[0])

    def test_transient_scenarios_and_success(self):
        for scenario in ("rate_limit", "timeout", "server_error", "success"):
            with self.subTest(scenario=scenario):
                eid = self.simulate(scenario)
                result = self.run_event(eid)
                if scenario != "success":
                    self.assertEqual(result["status"], "retrying")
                    result = self.run_event(eid)
                self.assertEqual(result["status"], "succeeded")
                self.assertIn("HTTP 200", result["detail"])
                self.assertFalse(self.run_event(eid)["processed"])

    def test_dead_letter_approval_and_bounded_replay(self):
        eid = self.simulate("permanent_error")
        for attempt in range(1, api.MAX_ATTEMPTS + 1):
            self.assertEqual(self.run_event(eid)["attempt"], attempt)
        self.assertFalse(self.run_event(eid)["processed"])
        path = f"/api/executions/{eid}/replay"
        self.assertEqual(self.post(path, {"approve": False}).status_code, 400)
        self.assertEqual(self.post(path, {"approve": "true"}).status_code, 422)
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(lambda _: self.post(path, {"approve": True}), range(2)))
        self.assertEqual(sorted(r.status_code for r in responses), [200, 409])
        self.assertEqual(self.run_event(eid)["status"], "dead_lettered")
        self.assertEqual(self.post(path, {"approve": True}).status_code, 409)
        detail = self.get(f"/api/executions/{eid}").json()
        self.assertEqual(len(detail["attempts"]), api.MAX_ATTEMPTS + 1)
        self.assertEqual(detail["event"]["status"], "dead_lettered")
        self.assertEqual(len(self.get("/api/audit").json()), 1)

    def test_selected_workflow_and_simulated_recovery(self):
        workflow = self.register()
        response = self.post("/api/demo/simulate?scenario=permanent_error&workflow_id=" + workflow["id"])
        self.assertEqual(response.status_code, 200)
        event_id = response.json()["id"]
        for _ in range(api.MAX_ATTEMPTS):
            self.run_event(event_id)
        replay_path = f"/api/executions/{event_id}/replay"
        self.assertEqual(self.post(replay_path, {"approve": False, "simulate_recovery": True}).status_code, 400)
        self.assertEqual(self.post(replay_path, {"approve": True, "simulate_recovery": True}).status_code, 200)
        self.assertEqual(self.run_event(event_id)["status"], "succeeded")
        self.assertFalse(self.run_event(event_id)["processed"])
        detail = self.get(f"/api/executions/{event_id}").json()
        self.assertEqual(detail["event"]["workflow_id"], workflow["id"])
        self.assertEqual(len(detail["attempts"]), api.MAX_ATTEMPTS + 1)
        self.assertEqual(detail["attempts"][-2]["outcome"], "dead_lettered")
        self.assertEqual(detail["attempts"][-1]["outcome"], "succeeded")
        self.assertEqual(self.get("/api/audit").json()[0]["action"], "replay_approved_after_simulated_recovery")
        self.assertEqual(self.post(replay_path, {"approve": True}).status_code, 409)
        self.assertEqual(self.post("/api/demo/simulate?workflow_id=unknown").status_code, 404)

    def test_workspace_scope(self):
        self.assertEqual(self.post("/api/workflows", {"name": "Other", "trigger": "other.event", "workspace": "other"}).status_code, 403)
        with api.conn() as connection:
            connection.execute("INSERT INTO workflows VALUES(?,?,?,?,?,?)", ("other-workflow", "other", "Other", "other", "test-secret", 0))
            connection.execute("INSERT INTO events(id,workspace,workflow_id,idem_key,source,payload,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)", ("other-event", "other", "other-workflow", "other-key", "other", "{}", "queued", 0, 0))
            connection.execute("INSERT INTO audit(workspace,event_id,actor,action,created_at) VALUES(?,?,?,?,?)", ("other", "other-event", "other", "replay_approved", 0))
        self.assertNotIn("other-workflow", [w["id"] for w in self.get("/api/workflows").json()])
        self.assertEqual(self.get("/api/executions").json(), [])
        self.assertEqual(self.get("/api/executions/other-event").status_code, 404)
        self.assertEqual(self.post("/api/executions/other-event/replay", {"approve": True}).status_code, 404)
        self.assertFalse(self.run_event("other-event")["processed"])
        self.assertEqual(self.get("/api/audit").json(), [])
        self.assertEqual(self.submit({"id": "other-workflow", "signing_secret": "test-secret"}).status_code, 404)

    def test_concurrent_worker_and_durability(self):
        ids = [self.simulate("success") for _ in range(100)]
        with ThreadPoolExecutor(max_workers=10) as pool:
            results = list(pool.map(self.run_event, [ids[0]] * 10))
        self.assertEqual(sum(r["processed"] for r in results), 1)
        for eid in ids[1:]:
            self.assertEqual(self.run_event(eid)["status"], "succeeded")
        api.init()
        rows = self.get("/api/executions").json()
        self.assertEqual(len(rows), 100)
        self.assertTrue(all(row["status"] == "succeeded" and row["attempts"] == 1 for row in rows))


if __name__ == "__main__":
    unittest.main()
