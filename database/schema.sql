-- AI CyberShield – SQLite schema (executed automatically at start-up; idempotent)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT    NOT NULL,              -- bcrypt hash, never the password
    role          TEXT    NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin')),
    is_demo       INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS scans (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    input_type    TEXT    NOT NULL CHECK (input_type IN ('url','email','sms')),
    input_preview TEXT    NOT NULL,              -- sanitised / redacted / truncated input
    risk_score    REAL    NOT NULL,
    confidence    REAL    NOT NULL,
    verdict       TEXT    NOT NULL CHECK (verdict IN ('Safe','Suspicious','High Risk')),
    report_json   TEXT    NOT NULL,              -- full explainable report
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE INDEX IF NOT EXISTS idx_scans_user_time ON scans(user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS feedback (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scan_id     INTEGER REFERENCES scans(id) ON DELETE SET NULL,
    rating      INTEGER CHECK (rating BETWEEN 1 AND 5),
    was_correct INTEGER,                         -- 1 = detection was right, 0 = wrong, NULL = n/a
    comment     TEXT,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
