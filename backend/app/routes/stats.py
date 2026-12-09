"""Dashboard + threat-report aggregates (per user) and admin overview (platform-wide, no scan content)."""
import json
import sqlite3
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query

from app.database import get_db
from app.security import get_current_user, require_admin
from app.services import scan_service
from ml.predict import analyzer

router = APIRouter(prefix="/api", tags=["stats"])
LABELS = ["Safe", "Suspicious", "High Risk"]
TYPES = ["url", "email", "sms"]


def _days(n: int) -> list[str]:
    today = datetime.now(timezone.utc).date()
    return [(today - timedelta(days=i)).isoformat() for i in range(n - 1, -1, -1)]


def _daily(db, days: int, user_id: int | None):
    start = _days(days)[0]
    cond, args = ("WHERE created_at >= ?" + (" AND user_id = ?" if user_id else ""), [start] + ([user_id] if user_id else []))
    rows = db.execute(f"SELECT substr(created_at,1,10) d, label, COUNT(*) c FROM scans {cond} GROUP BY d, label", args).fetchall()
    grid = {d: {l: 0 for l in LABELS} for d in _days(days)}
    for r in rows:
        if r["d"] in grid and r["label"] in grid[r["d"]]:
            grid[r["d"]][r["label"]] = r["c"]
    return [{"date": d, **v, "total": sum(v.values())} for d, v in grid.items()]


def _label_counts(db, user_id, input_type=None):
    q, args = "SELECT label, COUNT(*) c FROM scans WHERE user_id = ?", [user_id]
    if input_type:
        q += " AND input_type = ?"; args.append(input_type)
    got = {r["label"]: r["c"] for r in db.execute(q + " GROUP BY label", args).fetchall()}
    return {l: got.get(l, 0) for l in LABELS}


@router.get("/dashboard")
def dashboard(db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    uid = user["id"]
    labels = _label_counts(db, uid)
    total = sum(labels.values())
    avg = db.execute("SELECT AVG(risk_score) a FROM scans WHERE user_id = ?", (uid,)).fetchone()["a"] or 0
    by_type = {t: _label_counts(db, uid, t) for t in TYPES}
    recent = db.execute("SELECT * FROM scans WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 8", (uid,)).fetchall()
    ind = Counter()
    for r in db.execute("SELECT result_json FROM scans WHERE user_id = ? AND label != 'Safe' ORDER BY id DESC LIMIT 300", (uid,)).fetchall():
        for i in json.loads(r["result_json"]).get("indicators", []):
            if i["impact"] == "increases" and not i["id"].startswith("term:"):
                ind[i["title"]] += 1
    return {
        "totals": {"total": total, "safe": labels["Safe"], "suspicious": labels["Suspicious"], "high_risk": labels["High Risk"], "avg_risk": round(avg, 1),
                   "threat_rate": round((labels["Suspicious"] + labels["High Risk"]) / total * 100, 1) if total else 0},
        "by_type": by_type,
        "type_totals": {t: sum(v.values()) for t, v in by_type.items()},
        "daily": _daily(db, 14, uid),
        "recent": [scan_service.row_to_summary(r) for r in recent],
        "top_indicators": [{"title": k, "count": v} for k, v in ind.most_common(6)],
    }


@router.get("/reports/summary")
def threat_report(days: int = Query(30, ge=7, le=90), db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    uid = user["id"]
    rows = db.execute("SELECT id, input_type, risk_score, label, confidence, result_json, created_at, input_preview FROM scans WHERE user_id = ?", (uid,)).fetchall()
    buckets = [0] * 10
    cats, inds = Counter(), Counter()
    per_type = {t: {"count": 0, "risk_sum": 0, "conf_sum": 0} for t in TYPES}
    for r in rows:
        buckets[min(r["risk_score"] // 10, 9)] += 1
        p = per_type[r["input_type"]]
        p["count"] += 1; p["risk_sum"] += r["risk_score"]; p["conf_sum"] += r["confidence"]
        if r["label"] != "Safe":
            data = json.loads(r["result_json"])
            for h in data.get("highlights", []):
                if h["category"] != "Model-flagged term":
                    cats[h["category"]] += 1
            for i in data.get("indicators", []):
                if i["impact"] == "increases" and not i["id"].startswith("term:"):
                    inds[i["title"]] += 1
    fb = db.execute("SELECT verdict, COUNT(*) c FROM feedback WHERE user_id = ? GROUP BY verdict", (uid,)).fetchall()
    top = db.execute("SELECT id, input_type, input_preview, risk_score, label, confidence, created_at FROM scans WHERE user_id = ? ORDER BY risk_score DESC, id DESC LIMIT 5", (uid,)).fetchall()
    return {
        "total": len(rows),
        "labels": _label_counts(db, uid),
        "risk_histogram": [{"range": f"{i*10}-{i*10+9 if i < 9 else 100}", "count": c} for i, c in enumerate(buckets)],
        "per_type": {t: {"count": v["count"], "avg_risk": round(v["risk_sum"] / v["count"], 1) if v["count"] else 0,
                         "avg_confidence": round(v["conf_sum"] / v["count"], 1) if v["count"] else 0} for t, v in per_type.items()},
        "trend": _daily(db, days, uid),
        "threat_categories": [{"category": k, "count": v} for k, v in cats.most_common(8)],
        "top_indicators": [{"title": k, "count": v} for k, v in inds.most_common(8)],
        "feedback": {r["verdict"]: r["c"] for r in fb},
        "highest_risk": [scan_service.row_to_summary(r) for r in top],
    }


@router.get("/admin/overview")
def admin_overview(db: sqlite3.Connection = Depends(get_db), _=Depends(require_admin)):
    """Platform-wide aggregates only. Admins never see other users' scanned content."""
    def one(q, *a):
        return db.execute(q, a).fetchone()[0]
    labels = {r["label"]: r["c"] for r in db.execute("SELECT label, COUNT(*) c FROM scans GROUP BY label")}
    types = {r["input_type"]: r["c"] for r in db.execute("SELECT input_type, COUNT(*) c FROM scans GROUP BY input_type")}
    fb = {r["verdict"]: r["c"] for r in db.execute("SELECT verdict, COUNT(*) c FROM feedback GROUP BY verdict")}
    users = db.execute("SELECT u.id, u.name, u.email, u.role, u.created_at, (SELECT COUNT(*) FROM scans s WHERE s.user_id = u.id) scans FROM users u ORDER BY u.id DESC LIMIT 50").fetchall()
    return {
        "users": one("SELECT COUNT(*) FROM users"), "scans": one("SELECT COUNT(*) FROM scans"), "feedback": one("SELECT COUNT(*) FROM feedback"),
        "labels": {l: labels.get(l, 0) for l in LABELS}, "types": {t: types.get(t, 0) for t in TYPES}, "daily": _daily(db, 14, None),
        "feedback_verdicts": fb, "recent_users": [dict(u) for u in users],
        "recent_feedback": [dict(r) for r in db.execute("SELECT f.id, f.verdict, f.comment, f.scan_id, f.created_at, u.name FROM feedback f JOIN users u ON u.id = f.user_id ORDER BY f.id DESC LIMIT 25")],
        "model_card": analyzer.model_card(),
    }
