"""SQLite access for the classroom workspace. Each request gets one connection."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, isolation_level=None, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


@contextmanager
def transaction(db, write=False):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def initialize(db):
    db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))


def rows(db, sql, parameters=()):
    return [dict(row) for row in db.execute(sql, parameters)]


def project_data(db, pid):
    members = rows(db, "SELECT * FROM members WHERE project_id=? ORDER BY id", (pid,))
    tasks = rows(db, "SELECT * FROM tasks WHERE project_id=? ORDER BY due_date,id", (pid,))
    return members, tasks


def bump(db, pid):
    db.execute("UPDATE projects SET revision=revision+1,updated_at=CURRENT_TIMESTAMP WHERE id=?", (pid,))
