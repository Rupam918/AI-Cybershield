import json
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query

from ... import db, security

router = APIRouter(prefix="/api", tags=["dashboard"])
VERDICTS = ["Safe", "Suspicious", "High Risk"]
TYPES = ["url", "email", "sms"]


def _timeline(uid: int, days: int):
    start = (datetime.now(timezone.utc) - timedelta(days=days - 1)).strftime("%Y-%m-%d")
    rows = db.many("SELECT substr(created_at,1,10) d, verdict, COUNT(*) n FROM scans WHERE user_id=? AND substr(created_at,1,10)>=? GROUP BY d, verdict", (uid, start))
    labels = [(datetime.now(timezone.utc) - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d") for i in range(days)]
    series = {v: [0] * days for v in VERDICTS}
    for r in rows:
        if r["d"] in labels:
            series[r["verdict"]][labels.index(r["d"])] = r["n"]
    return {"labels": labels, "series": series}


@router.get("/dashboard/stats")
def stats(user: dict = Depends(security.current_user)):
    uid = user["id"]
    total = db.one("SELECT COUNT(*) n, COALESCE(AVG(risk_score),0) a, COALESCE(AVG(confidence),0) c FROM scans WHERE user_id=?", (uid,))
    by_verdict = {v: 0 for v in VERDICTS}
    for r in db.many("SELECT verdict, COUNT(*) n FROM scans WHERE user_id=? GROUP BY verdict", (uid,)):
        by_verdict[r["verdict"]] = r["n"]
    by_type = {t: 0 for t in TYPES}
    for r in db.many("SELECT input_type, COUNT(*) n FROM scans WHERE user_id=? GROUP BY input_type", (uid,)):
        by_type[r["input_type"]] = r["n"]
    url_v = {v: 0 for v in VERDICTS}
    for r in db.many("SELECT verdict, COUNT(*) n FROM scans WHERE user_id=? AND input_type='url' GROUP BY verdict", (uid,)):
        url_v[r["verdict"]] = r["n"]
    recent = db.many("SELECT id,input_type,substr(input_preview,1,90) AS input_preview,risk_score,verdict,created_at FROM scans WHERE user_id=? ORDER BY id DESC LIMIT 8", (uid,))
    n = total["n"]
    return {
        "total_scans": n, "by_verdict": by_verdict, "by_type": by_type, "url_by_verdict": url_v,
        "safe_urls": url_v["Safe"], "suspicious_urls": url_v["Suspicious"], "high_risk_detections": by_verdict["High Risk"],
        "avg_risk_score": round(total["a"], 1), "avg_confidence": round(total["c"], 1),
        "high_risk_rate": round(by_verdict["High Risk"] / n * 100, 1) if n else 0.0,
        "threat_rate": round((by_verdict["Suspicious"] + by_verdict["High Risk"]) / n * 100, 1) if n else 0.0,
        "timeline": _timeline(uid, 14), "recent": recent,
    }


@router.get("/reports/threats")
def threat_report(days: int = Query(30, ge=1, le=90), user: dict = Depends(security.current_user)):
    uid = user["id"]
    rows = db.many("SELECT id,input_type,input_preview,risk_score,verdict,created_at,report_json FROM scans WHERE user_id=? ORDER BY id DESC LIMIT 500", (uid,))
    bins = [0] * 5
    ind, tactics, matrix = Counter(), Counter(), {t: {v: 0 for v in VERDICTS} for t in TYPES}
    for r in rows:
        bins[min(int(r["risk_score"] // 20), 4)] += 1
        matrix[r["input_type"]][r["verdict"]] += 1
        rep = json.loads(r["report_json"])
        for i in rep.get("indicators", []):
            if i["direction"] == "increase" and not i["name"].startswith("stat_"):
                ind[i["label"]] += 1
        for f in rep.get("rule_flags", []):
            if f["category"] != "url_check":
                tactics[f["label"]] += 1
    high = [{k: r[k] for k in ("id", "input_type", "risk_score", "verdict", "created_at")} | {"input_preview": r["input_preview"][:90]}
            for r in rows if r["verdict"] == "High Risk"][:10]
    return {
        "scans_analysed": len(rows), "risk_histogram": {"labels": ["0-19", "20-39", "40-59", "60-79", "80-100"], "counts": bins},
        "matrix": matrix, "top_indicators": ind.most_common(8), "top_tactics": tactics.most_common(8),
        "timeline": _timeline(uid, days if days <= 30 else 30), "recent_high_risk": high,
    }
