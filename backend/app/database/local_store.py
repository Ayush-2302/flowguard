"""SQLite storage for the credential-free, loopback-only FlowGuard release."""

from contextlib import contextmanager
import os
from pathlib import Path
import re
import sqlite3
from types import SimpleNamespace

from bson import ObjectId
from fastapi import HTTPException


DB_PATH = Path(os.getenv("FLOWGUARD_LOCAL_DB", str(Path(__file__).resolve().parents[1] / "local.sqlite3")))


@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    with connection() as db:
        db.executescript("""
          CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, username TEXT NOT NULL, username_key TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, role TEXT NOT NULL, email TEXT, is_active INTEGER NOT NULL,
            created_at TEXT NOT NULL
          );
          CREATE TABLE IF NOT EXISTS documents (
            owner_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            database_name TEXT NOT NULL, filename TEXT NOT NULL, content TEXT NOT NULL,
            PRIMARY KEY(owner_id, database_name, filename)
          );
        """)


def user_dict(row):
    user = dict(row)
    user["_id"] = ObjectId(user.pop("id"))
    user.pop("username_key")
    user["is_active"] = bool(user["is_active"])
    return user


class LocalUsers:
    """The limited user-collection interface used by existing authentication services."""

    def find(self, query):
        if query:
            raise ValueError("Unsupported local user query")
        with connection() as db:
            return [user_dict(row) for row in db.execute("SELECT * FROM users ORDER BY created_at")]

    def find_one(self, query):
        if "_id" in query:
            with connection() as db:
                row = db.execute("SELECT * FROM users WHERE id=?", (str(query["_id"]),)).fetchone()
                return user_dict(row) if row else None
        pattern = query["username"]["$regex"]
        return next((user for user in self.find({}) if re.fullmatch(pattern, user["username"], re.IGNORECASE)), None)

    def count_documents(self, query):
        return len(self.find(query))

    def insert_one(self, user):
        user_id = ObjectId()
        try:
            with connection() as db:
                db.execute("BEGIN IMMEDIATE")
                if user["role"] == "auto":
                    user["role"] = "user" if db.execute("SELECT 1 FROM users LIMIT 1").fetchone() else "admin"
                db.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)", (
                    str(user_id), user["username"], user["username"].casefold(), user["password_hash"],
                    user["role"], user.get("email"), user["is_active"], user["created_at"],
                ))
        except sqlite3.IntegrityError as error:
            raise HTTPException(409, "Username is already registered") from error
        return SimpleNamespace(inserted_id=user_id)

    def update_one(self, query, update):
        user = self.find_one(query)
        if not user:
            return SimpleNamespace(matched_count=0)
        values = update["$set"]
        if len(values) != 1:
            raise ValueError("Unsupported local user update")
        field, value = next(iter(values.items()))
        if field not in {"is_active", "role", "password_hash"}:
            raise ValueError("Unsupported local user field")
        with connection() as db:
            result = db.execute(f"UPDATE users SET {field}=? WHERE id=?", (value, str(user["_id"])))
            return SimpleNamespace(matched_count=result.rowcount)

    def delete_one(self, query):
        with connection() as db:
            result = db.execute("DELETE FROM users WHERE id=?", (str(query["_id"]),))
            return SimpleNamespace(deleted_count=result.rowcount)
