import sqlite3
import time
import uuid
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "memory.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    created_at REAL NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    summarized_upto INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL UNIQUE,
    embedding BLOB,
    source_session TEXT,
    created_at REAL NOT NULL
);
"""


def connect(path=None):
    # path=":memory:" gives a throwaway database that lives only in RAM (good for tests).
    # With no path we use DB_PATH, looked up now so tests can point it somewhere else.
    if path is None:
        path = DB_PATH
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def new_session(conn):
    session_id = uuid.uuid4().hex[:12]
    conn.execute(
        "INSERT INTO sessions (id, created_at) VALUES (?, ?)",
        (session_id, time.time()),
    )
    conn.commit()
    return session_id


def get_session(conn, session_id):
    row = conn.execute(
        "SELECT id, summary, summarized_upto FROM sessions WHERE id = ?",
        (session_id,),
    ).fetchone()
    return dict(row) if row else None


def set_summary(conn, session_id, summary, summarized_upto):
    conn.execute(
        "UPDATE sessions SET summary = ?, summarized_upto = ? WHERE id = ?",
        (summary, summarized_upto, session_id),
    )
    conn.commit()


def add_message(conn, session_id, role, content):
    conn.execute(
        "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
        (session_id, role, content, time.time()),
    )
    conn.commit()


def get_messages(conn, session_id, last_n=None, after_id=0):
    # returns oldest first; after_id skips messages already folded into the summary;
    # last_n keeps only the most recent n
    rows = conn.execute(
        "SELECT id, role, content FROM messages WHERE session_id = ? AND id > ? ORDER BY id",
        (session_id, after_id),
    ).fetchall()
    messages = [dict(r) for r in rows]
    if last_n is not None:
        messages = messages[-last_n:]
    return messages


def add_fact(conn, text, session_id=None):
    # returns True if the fact is new, False if we already had it
    cur = conn.execute(
        "INSERT OR IGNORE INTO facts (text, source_session, created_at) VALUES (?, ?, ?)",
        (text.strip(), session_id, time.time()),
    )
    conn.commit()
    return cur.rowcount == 1


def list_facts(conn):
    rows = conn.execute("SELECT id, text FROM facts ORDER BY id").fetchall()
    return [dict(r) for r in rows]