"""SQLite access layer. All queries are parameterised (no string-built SQL values)."""
import sqlite3
from contextlib import contextmanager

from . import config


def init_db():
    with get_conn() as c:
        c.executescript(config.SCHEMA_PATH.read_text(encoding="utf-8"))


@contextmanager
def get_conn():
    conn = sqlite3.connect(config.DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def one(sql, params=()):
    with get_conn() as c:
        r = c.execute(sql, params).fetchone()
        return dict(r) if r else None


def many(sql, params=()):
    with get_conn() as c:
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def execute(sql, params=()):
    with get_conn() as c:
        cur = c.execute(sql, params)
        return cur.lastrowid
