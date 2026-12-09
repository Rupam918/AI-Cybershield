import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from app import config
from app.database import get_db
from app.samples import SAMPLES
from app.schemas import FeedbackIn
from app.security import get_current_user, rate_limit
from app.services.scan_service import now_iso
from ml.predict import analyzer

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/health")
def health():
    return {"status": "ok", "demo_mode": config.DEMO_MODE}


@router.get("/model-info")
def model_info():
    card = analyzer.model_card()
    return {**card, "limitations": [
        "Trained on a synthetic demonstration dataset: reported metrics are optimistic and NOT production-grade.",
        "URLs are judged on structure only; the page content, WHOIS age and live reputation are not checked (by design - nothing is ever fetched).",
        "Compromised legitimate websites and brand-new attack styles can be missed (false negatives).",
        "Unusual but harmless links or messages can be flagged (false positives).",
        "Email/SMS models were tuned for English and Indian-English scam patterns.",
    ]}


@router.get("/samples")
def samples():
    return SAMPLES


@router.post("/feedback", status_code=201, dependencies=[Depends(rate_limit("feedback", 20))])
def feedback(body: FeedbackIn, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    if body.scan_id is not None and not db.execute("SELECT 1 FROM scans WHERE id = ? AND user_id = ?", (body.scan_id, user["id"])).fetchone():
        raise HTTPException(404, "Scan not found")
    if body.verdict == "general" and not body.comment:
        raise HTTPException(422, "Please write a comment")
    cur = db.execute("INSERT INTO feedback (user_id, scan_id, verdict, comment, created_at) VALUES (?,?,?,?,?)",
                     (user["id"], body.scan_id, body.verdict, body.comment, now_iso()))
    return {"id": cur.lastrowid, "status": "received"}
