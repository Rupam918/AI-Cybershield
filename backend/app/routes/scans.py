import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.database import get_db
from app.schemas import EmailScanIn, SmsScanIn, UrlScanIn
from app.security import get_current_user, rate_limit
from app.services import scan_service
from app.services.pdf_report import build_pdf
from ml.features import InvalidURL

router = APIRouter(prefix="/api", tags=["scans"])
scan_limit = Depends(rate_limit("scan", 60))


def _run(kind: str, raw: str, db, user):
    try:
        result = scan_service.analyze(kind, raw)
    except InvalidURL as exc:
        raise HTTPException(422, str(exc))
    return scan_service.store(db, user["id"], result)


@router.post("/scan/url", dependencies=[scan_limit])
def scan_url(body: UrlScanIn, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    return _run("url", body.url, db, user)


@router.post("/scan/email", dependencies=[scan_limit])
def scan_email(body: EmailScanIn, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    return _run("email", body.text, db, user)


@router.post("/scan/sms", dependencies=[scan_limit])
def scan_sms(body: SmsScanIn, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    return _run("sms", body.text, db, user)


@router.get("/scans")
def list_scans(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), input_type: Optional[str] = Query(None, pattern="^(url|email|sms)$"),
               label: Optional[str] = Query(None, pattern="^(Safe|Suspicious|High Risk)$"), q: Optional[str] = Query(None, max_length=100),
               db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    where, args = ["user_id = ?"], [user["id"]]
    if input_type:
        where.append("input_type = ?"); args.append(input_type)
    if label:
        where.append("label = ?"); args.append(label)
    if q:
        where.append("input_preview LIKE ? ESCAPE '\\'")
        args.append("%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    clause = " AND ".join(where)
    total = db.execute(f"SELECT COUNT(*) c FROM scans WHERE {clause}", args).fetchone()["c"]
    rows = db.execute(f"SELECT * FROM scans WHERE {clause} ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?", [*args, limit, offset]).fetchall()
    return {"total": total, "limit": limit, "offset": offset, "items": [scan_service.row_to_summary(r) for r in rows]}


def _own(db, user, scan_id: int):
    row = db.execute("SELECT * FROM scans WHERE id = ? AND user_id = ?", (scan_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Scan not found")
    return row


@router.get("/scans/{scan_id}")
def get_scan(scan_id: int, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    return scan_service.row_to_report(_own(db, user, scan_id))


@router.get("/scans/{scan_id}/report.pdf")
def scan_pdf(scan_id: int, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    report = scan_service.row_to_report(_own(db, user, scan_id))
    pdf = build_pdf(report, user["name"])
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="cybershield-report-{scan_id}.pdf"'})


@router.delete("/scans/{scan_id}", status_code=204)
def delete_scan(scan_id: int, db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    _own(db, user, scan_id)
    db.execute("DELETE FROM scans WHERE id = ? AND user_id = ?", (scan_id, user["id"]))
    return Response(status_code=204)


@router.delete("/scans")
def clear_history(db: sqlite3.Connection = Depends(get_db), user=Depends(get_current_user)):
    cur = db.execute("DELETE FROM scans WHERE user_id = ?", (user["id"],))
    return {"deleted": cur.rowcount}
