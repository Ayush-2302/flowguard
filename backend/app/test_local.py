import os
from pathlib import Path
import tempfile
import unittest

os.environ["FLOWGUARD_MODE"] = "local"

from fastapi.testclient import TestClient
from app.database import local_store
from app.main import app


class LocalProductTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(setattr, local_store, "DB_PATH", local_store.DB_PATH)
        local_store.DB_PATH = Path(self.temp.name) / "test.sqlite3"
        self.client = self.enterContext(TestClient(app))
        self.admin = self.register("demo-admin")
        self.user = self.register("demo-user")

    def register(self, username):
        response = self.client.post("/api/auth/register", json={"username": username, "password": "test-password"})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def headers(self, identity):
        return {"Authorization": f"Bearer {identity['access_token']}"}

    def upload(self, identity, namespace, content=b"Project Orion requires approval before any production replay.", name="policy.txt"):
        return self.client.post("/api/upload", files={"file": (name, content, "text/plain")}, data={"database": namespace}, headers=self.headers(identity))

    def test_registration_auth_and_password_security(self):
        self.assertEqual(self.admin["user"]["role"], "admin")
        self.assertEqual(self.user["user"]["role"], "user")
        response = self.client.post("/api/auth/login", json={"username": "DEMO-USER", "password": "test-password"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.post("/api/auth/login", json={"username": ".*", "password": "test-password"}).status_code, 401)
        self.assertEqual(self.client.post("/api/auth/reset-password", json={"username": "demo-user", "new_password": "wrong-reset"}).status_code, 403)
        response = self.client.post("/api/auth/change-password", json={"current_password": "test-password", "new_password": "new-password"}, headers=self.headers(self.user))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.post("/api/auth/login", json={"username": "demo-user", "password": "new-password"}).status_code, 200)

    def test_admin_management(self):
        user_id = self.user["user"]["id"]
        self.assertEqual(self.client.get("/api/admin/users", headers=self.headers(self.user)).status_code, 403)
        self.assertEqual(len(self.client.get("/api/admin/users", headers=self.headers(self.admin)).json()), 2)
        response = self.client.patch(f"/api/admin/users/{user_id}/status", json={"is_active": False}, headers=self.headers(self.admin))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me", headers=self.headers(self.user)).status_code, 403)

    def test_document_upload_retrieval_and_isolation(self):
        self.assertEqual(self.upload(self.admin, "mongo").status_code, 200)
        self.assertEqual(self.upload(self.admin, "postgres").status_code, 200)
        self.assertEqual(self.client.get("/api/collections", headers=self.headers(self.admin)).json(), {"mongo": ["policy.txt"], "postgres": ["policy.txt"]})
        self.assertEqual(self.client.get("/api/collections", headers=self.headers(self.user)).json(), {"mongo": [], "postgres": []})
        self.assertEqual(self.client.get("/api/collections").status_code, 401)
        for path, body in (("/api/ask", {"question": "What requires approval?", "collection_name": "policy.txt"}), ("/api/pdf-query", {"query": "What requires approval?", "file_name": "policy.txt"})):
            with self.subTest(path=path):
                self.assertEqual(self.client.post(path, json=body, headers=self.headers(self.user)).status_code, 403)
                response = self.client.post(path, json=body, headers=self.headers(self.admin))
                self.assertEqual(response.status_code, 200)
                self.assertIn("Project Orion", response.json()["answer"])
                self.assertEqual(response.json()["sources"][0]["metadata"]["source"], "policy.txt")
        response = self.client.post("/api/ask", json={"question": "volcano weather"}, headers=self.headers(self.admin))
        self.assertEqual(response.json()["sources"], [])

    def test_validation_and_duplicate_account(self):
        self.assertEqual(self.client.post("/api/auth/register", json={"username": "DEMO-USER", "password": "test-password"}).status_code, 409)
        self.assertEqual(self.upload(self.user, "invalid").status_code, 400)
        self.assertEqual(self.upload(self.user, "mongo", b"", name="empty.txt").status_code, 422)
        self.assertEqual(self.upload(self.user, "mongo", b"text", name="invalid.exe").status_code, 415)


if __name__ == "__main__":
    unittest.main()
