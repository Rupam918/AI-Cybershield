"""Demo-mode seeding: demo accounts + a realistic scan history so the dashboard is populated."""
import random
import sqlite3
from datetime import datetime, timedelta, timezone

from app import config
from app.samples import SAMPLES
from app.security import hash_password
from app.services import scan_service
from ml.features import InvalidURL


def _ensure_user(db: sqlite3.Connection, u: dict) -> int:
    row = db.execute("SELECT id FROM users WHERE email = ?", (u["email"],)).fetchone()
    if row:
        return row["id"]
    cur = db.execute("INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?,?,?,?,?)",
                     (u["name"], u["email"], hash_password(u["password"]), u["role"], scan_service.now_iso()))
    db.commit()
    return cur.lastrowid


def seed_demo(db: sqlite3.Connection) -> None:
    if not config.DEMO_MODE:
        return
    demo_id = _ensure_user(db, config.DEMO_USER)
    _ensure_user(db, config.DEMO_ADMIN)
    if db.execute("SELECT COUNT(*) c FROM scans WHERE user_id = ?", (demo_id,)).fetchone()["c"]:
        return
    rng = random.Random(2026)
    items = [(k, s["text"]) for k, lst in SAMPLES.items() for s in lst]
    now = datetime.now(timezone.utc)
    for i in range(36):
        kind, text = rng.choice(items)
        try:
            result = scan_service.analyze(kind, text)
        except InvalidURL:
            continue
        when = now - timedelta(days=rng.randint(0, 13), hours=rng.randint(0, 23), minutes=rng.randint(0, 59))
        scan_service.store(db, demo_id, result, when.strftime("%Y-%m-%dT%H:%M:%SZ"))
