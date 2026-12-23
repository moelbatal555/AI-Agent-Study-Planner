import json
import sqlite3
from contextlib import contextmanager

from config import DB_PATH


@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, subject TEXT, deadline TEXT, status TEXT DEFAULT 'pending')")
    con.execute("CREATE TABLE IF NOT EXISTS pending(id INTEGER PRIMARY KEY, action TEXT, payload TEXT)")
    try:
        with con:
            yield con
    finally:
        con.close()


def rows(query, args=()):
    with connect() as con:
        return [dict(r) for r in con.execute(query, args)]


def queue(action, payload):
    with connect() as con:
        con.execute("INSERT INTO pending(action, payload) VALUES(?, ?)", (action, json.dumps(payload)))
    return f"Queued '{action}' {payload}. Waiting for the student to approve it."


def resolve(pending_id, approved):
    with connect() as con:
        item = con.execute("SELECT * FROM pending WHERE id=?", (pending_id,)).fetchone()
        if not item:
            return
        if approved:
            data = json.loads(item["payload"])
            if item["action"] == "add":
                con.execute("INSERT INTO tasks(title, subject, deadline) VALUES(:title, :subject, :deadline)", data)
            elif item["action"] == "complete":
                con.execute("UPDATE tasks SET status='done' WHERE id=:task_id", data)
            elif item["action"] == "delete":
                con.execute("DELETE FROM tasks WHERE id=:task_id", data)
        con.execute("DELETE FROM pending WHERE id=?", (pending_id,))
