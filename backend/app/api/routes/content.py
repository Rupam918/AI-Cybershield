import json

from fastapi import APIRouter, Depends

from ml import predictor

from ... import config, db, security
from ...schemas import FeedbackIn

router = APIRouter(prefix="/api", tags=["content"])


@router.get("/awareness")
def awareness():
    return json.loads((config.CONTENT_DIR / "awareness.json").read_text(encoding="utf-8"))


@router.get("/samples")
def samples():
    """Sample test cases for demo mode (public; contains only defanged-at-display text)."""
    return json.loads(config.SAMPLE_CASES.read_text(encoding="utf-8"))


@router.get("/model/info")
def model_info():
    return predictor.model_report()


@router.post("/feedback")
def feedback(body: FeedbackIn, user: dict = Depends(security.current_user)):
    if body.scan_id is not None and not db.one("SELECT id FROM scans WHERE id=? AND user_id=?", (body.scan_id, user["id"])):
        from fastapi import HTTPException
        raise HTTPException(404, "Scan not found.")
    comment = " ".join((body.comment or "").split())[:1000] or None
    fid = db.execute("INSERT INTO feedback (user_id,scan_id,rating,was_correct,comment) VALUES (?,?,?,?,?)",
                     (user["id"], body.scan_id, body.rating, None if body.was_correct is None else int(body.was_correct), comment))
    return {"id": fid, "message": "Thank you for your feedback!"}
