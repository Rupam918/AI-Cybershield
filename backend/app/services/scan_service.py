"""Orchestrates sanitise -> analyse -> persist."""
import json

from ml import analyzer

from .. import db
from . import sanitizer


def _save(user_id: int, kind: str, preview: str, report: dict) -> dict:
    sid = db.execute(
        "INSERT INTO scans (user_id,input_type,input_preview,risk_score,confidence,verdict,report_json) VALUES (?,?,?,?,?,?,?)",
        (user_id, kind, preview[:2000], report["risk_score"], report["confidence"], report["verdict"], json.dumps(report)))
    return get_scan(user_id, sid)


def get_scan(user_id: int | None, scan_id: int) -> dict | None:
    row = (db.one("SELECT * FROM scans WHERE id=? AND user_id=?", (scan_id, user_id)) if user_id is not None
           else db.one("SELECT * FROM scans WHERE id=?", (scan_id,)))
    if not row:
        return None
    report = json.loads(row.pop("report_json"))
    return {**row, "report": report}


def scan_url(user_id: int, raw: str) -> dict:
    url, assumed = sanitizer.clean_url(raw)
    report = analyzer.analyze_url(url, assumed_scheme=assumed)
    report["redactions"] = 0
    return _save(user_id, "url", url, report)


def scan_text(user_id: int, kind: str, raw: str) -> dict:
    text, redactions = sanitizer.clean_text(raw, min_len=5)
    report = analyzer.analyze_text(kind, text)
    report["redactions"] = redactions
    return _save(user_id, kind, text, report)
