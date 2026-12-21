import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(os.environ.get("EDUASSIST_DB", Path(__file__).parent / "data" / "progress.sqlite3"))

@contextmanager
def connect(path=DB_PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        with con:
            yield con
    finally:
        con.close()

def init(path=DB_PATH):
    with connect(path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY, attempt_key TEXT UNIQUE NOT NULL,
            subject TEXT NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL,
            created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CHECK(total > 0 AND score BETWEEN 0 AND total)
        );
        CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY, kind TEXT NOT NULL,
            subject TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)

def log(kind, subject, path=DB_PATH):
    with connect(path) as con:
        con.execute("INSERT INTO activity(kind, subject) VALUES (?, ?)", (kind, subject))

def save_attempt(key, subject, score, total, path=DB_PATH):
    with connect(path) as con:
        con.execute("INSERT OR IGNORE INTO attempts(attempt_key,subject,score,total) VALUES (?,?,?,?)",
                    (key, subject, score, total))

def attempts(path=DB_PATH):
    with connect(path) as con:
        return [dict(r) for r in con.execute("SELECT * FROM attempts ORDER BY id DESC")]

def counts(path=DB_PATH):
    with connect(path) as con:
        return {r["kind"]: r["n"] for r in con.execute("SELECT kind, count(*) AS n FROM activity GROUP BY kind")}

def reset(path=DB_PATH):
    with connect(path) as con:
        con.execute("DELETE FROM attempts")
        con.execute("DELETE FROM activity")
