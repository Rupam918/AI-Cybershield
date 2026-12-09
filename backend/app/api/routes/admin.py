import subprocess
import sys

from fastapi import APIRouter, Depends, HTTPException

from ml import predictor

from ... import config, db, security

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(security.admin_user)])


@router.get("/overview")
def overview():
    users = db.one("SELECT COUNT(*) n FROM users")["n"]
    scans = db.one("SELECT COUNT(*) n FROM scans")["n"]
    fb = db.one("SELECT COUNT(*) n, AVG(rating) r, SUM(was_correct=1) ok, SUM(was_correct=0) bad FROM feedback")
    by_verdict = {r["verdict"]: r["n"] for r in db.many("SELECT verdict, COUNT(*) n FROM scans GROUP BY verdict")}
    by_type = {r["input_type"]: r["n"] for r in db.many("SELECT input_type, COUNT(*) n FROM scans GROUP BY input_type")}
    daily = db.many("SELECT substr(created_at,1,10) d, COUNT(*) n FROM scans GROUP BY d ORDER BY d DESC LIMIT 14")[::-1]
    judged = (fb["ok"] or 0) + (fb["bad"] or 0)
    return {
        "users": users, "scans": scans, "feedback_count": fb["n"], "avg_rating": round(fb["r"] or 0, 2),
        "user_agreement_rate": round((fb["ok"] or 0) / judged * 100, 1) if judged else None,
        "by_verdict": by_verdict, "by_type": by_type, "daily": daily, "model": predictor.model_report(),
    }


@router.get("/users")
def users():
    return db.many("SELECT u.id,u.name,u.email,u.role,u.is_demo,u.created_at,(SELECT COUNT(*) FROM scans s WHERE s.user_id=u.id) AS scans FROM users u ORDER BY u.id DESC LIMIT 200")


@router.get("/feedback")
def feedback():
    return db.many("SELECT f.id,f.scan_id,f.rating,f.was_correct,f.comment,f.created_at,u.email FROM feedback f JOIN users u ON u.id=f.user_id ORDER BY f.id DESC LIMIT 200")


@router.post("/retrain")
def retrain():
    """Re-run the training script (synthetic data unless CSVs are replaced)."""
    r = subprocess.run([sys.executable, "-m", "ml.train"], cwd=config.ROOT, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise HTTPException(500, "Training failed: " + r.stderr[-400:])
    predictor.reload()
    return {"status": "ok", "report": predictor.model_report()}
