from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response

from ... import db, security
from ...schemas import TextScanIn, UrlScanIn
from ...services import pdf_report, scan_service

router = APIRouter(prefix="/api", tags=["scans"])
guard = [Depends(security.scan_limiter)]


@router.post("/scan/url", dependencies=guard)
def scan_url(body: UrlScanIn, user: dict = Depends(security.current_user)):
    return scan_service.scan_url(user["id"], body.url)


@router.post("/scan/email", dependencies=guard)
def scan_email(body: TextScanIn, user: dict = Depends(security.current_user)):
    return scan_service.scan_text(user["id"], "email", body.text)


@router.post("/scan/sms", dependencies=guard)
def scan_sms(body: TextScanIn, user: dict = Depends(security.current_user)):
    return scan_service.scan_text(user["id"], "sms", body.text)


@router.get("/scans")
def list_scans(type: str | None = Query(None, pattern="^(url|email|sms)$"),
               verdict: str | None = Query(None, pattern="^(Safe|Suspicious|High Risk)$"),
               q: str | None = Query(None, max_length=100), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
               user: dict = Depends(security.current_user)):
    where, params = ["user_id=?"], [user["id"]]
    if type:
        where.append("input_type=?"); params.append(type)
    if verdict:
        where.append("verdict=?"); params.append(verdict)
    if q:
        where.append("input_preview LIKE ? ESCAPE '\\'")
        params.append("%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%")
    w = " AND ".join(where)
    total = db.one(f"SELECT COUNT(*) n FROM scans WHERE {w}", params)["n"]
    rows = db.many(f"SELECT id,input_type,substr(input_preview,1,160) AS input_preview,risk_score,confidence,verdict,created_at "
                   f"FROM scans WHERE {w} ORDER BY id DESC LIMIT ? OFFSET ?", params + [limit, offset])
    return {"total": total, "items": rows}


@router.get("/scans/{scan_id}")
def get_scan(scan_id: int, user: dict = Depends(security.current_user)):
    s = scan_service.get_scan(user["id"], scan_id)
    if not s:
        raise HTTPException(404, "Scan not found.")
    return s


@router.get("/scans/{scan_id}/pdf")
def scan_pdf(scan_id: int, user: dict = Depends(security.current_user)):
    s = scan_service.get_scan(user["id"], scan_id)
    if not s:
        raise HTTPException(404, "Scan not found.")
    return Response(pdf_report.build_pdf(s), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="cybershield-report-{scan_id}.pdf"'})


@router.delete("/scans/{scan_id}")
def delete_scan(scan_id: int, user: dict = Depends(security.current_user)):
    db.execute("DELETE FROM scans WHERE id=? AND user_id=?", (scan_id, user["id"]))
    return {"deleted": scan_id}


@router.delete("/scans")
def clear_history(user: dict = Depends(security.current_user)):
    n = db.one("SELECT COUNT(*) n FROM scans WHERE user_id=?", (user["id"],))["n"]
    db.execute("DELETE FROM scans WHERE user_id=?", (user["id"],))
    return {"deleted": n}
