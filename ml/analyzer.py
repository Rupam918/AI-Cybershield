"""
High-level analysis: combines the trained model, deterministic heuristic checks and
plain-language recommendations into one report dict (the JSON the API returns / stores).

Nothing here opens, fetches or resolves any URL found in the input.
"""
from __future__ import annotations

from ml import predictor
from ml.indicators import find_rule_flags, merge_spans
from ml.text_features import extract_urls
from ml.url_features import defang, url_notes

SAFE_MAX, HIGH_MIN = 35, 65  # risk-score thresholds


def verdict_for(score: float) -> str:
    return "Safe" if score < SAFE_MAX else ("Suspicious" if score < HIGH_MIN else "High Risk")


LIMITATIONS = (
    "Automated analysis is probabilistic and can produce false positives and false negatives. "
    "The link/message was NOT opened or fetched, so page content, redirects and domain age were not inspected. "
    "Treat 'Safe' as 'no strong red flags found', never as a guarantee. When in doubt, contact the organisation through its official app or website."
)


def _model_block(kind: str) -> dict:
    rep = predictor.model_report()
    m = rep.get("models", {}).get({"url": "url", "email": "email", "sms": "sms"}[kind], {})
    return {
        "name": m.get("algorithm", "unknown"), "version": rep.get("version", "?"), "demo_mode": rep.get("demo_mode", True),
        "data_source": m.get("data_source", "synthetic"),
        "notice": rep.get("disclaimer", "DEMO MODEL - not production-grade."),
    }


def normalize_link(u: str) -> str:
    import re
    return u if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", u) else "https://" + u.lstrip("/")


def recommendations(kind: str, verdict: str, flag_cats: set[str], url_flagged: bool) -> list[str]:
    rec: list[str] = []
    if verdict == "High Risk":
        rec.append("Do NOT click any link, open any attachment or reply to this " + ("link." if kind == "url" else "message."))
    elif verdict == "Suspicious":
        rec.append("Treat this with caution: do not enter passwords, card details or OTPs until you have verified it independently.")
    else:
        rec.append("No strong phishing indicators were found, but stay alert: type the official address yourself rather than trusting links.")
    if "otp_request" in flag_cats or kind == "sms":
        rec.append("Never share an OTP, PIN or CVV with anyone - banks and genuine services never ask for it.")
    if {"credential_request", "financial_request"} & flag_cats or kind == "url":
        rec.append("Verify by opening the organisation's official website or app yourself (not via this link) or calling the number printed on your card/statement.")
    if "threat" in flag_cats or "urgency" in flag_cats:
        rec.append("Pressure and deadlines are a manipulation tactic. Pause, and verify before acting.")
    if "attachment_lure" in flag_cats:
        rec.append("Do not open unexpected attachments or enable macros/content.")
    if url_flagged:
        rec.append("At least one link in the message looks malicious on its own; do not visit it.")
    if verdict != "Safe":
        rec.append("Report it: in India use cybercrime.gov.in or helpline 1930; otherwise your national cybercrime portal. Then delete the message and block the sender.")
        rec.append("If you already entered credentials, change that password immediately, enable 2-factor authentication and contact your bank if money is involved.")
    return rec


def analyze_url(url: str, assumed_scheme: bool = False) -> dict:
    res = predictor.explain_url(url)
    score = round(res["probability"] * 100, 1)
    verdict = verdict_for(score)
    notes = url_notes(url)
    flags = [{"category": "url_check", "label": n["label"], "severity": n["severity"], "why": n["detail"], "matches": [], "count": 1} for n in notes]
    if assumed_scheme:
        flags.append({"category": "url_check", "label": "No scheme supplied", "severity": "low",
                      "why": "No http/https was given, so https:// was assumed for analysis.", "matches": [], "count": 1})
    return {
        "input_type": "url", "risk_score": score, "verdict": verdict, "confidence": round(res["confidence"] * 100, 1),
        "phishing_probability": round(res["probability"], 4), "defanged": defang(url), "indicators": res["indicators"],
        "impact_unit": res["impact_unit"], "rule_flags": flags, "highlights": [], "links": [],
        "recommendations": recommendations("url", verdict, set(), False),
        "model": _model_block("url"), "limitations": LIMITATIONS,
        "details": {"features": {k: round(v, 3) for k, v in res["features"].items()}},
    }


def analyze_text(kind: str, text: str) -> dict:
    res = predictor.explain_text(kind, text)
    p = res["probability"]
    indicators = list(res["indicators"])

    links = []
    for raw, s, e in extract_urls(text)[:10]:
        u = normalize_link(raw)
        pr = predictor.explain_url(u)
        sc = round(pr["probability"] * 100, 1)
        links.append({"url": raw, "defanged": defang(raw), "risk_score": sc, "verdict": verdict_for(sc), "start": s, "end": e,
                      "top_reasons": [i["label"] for i in pr["indicators"] if i["direction"] == "increase"][:3]})
    max_link = max((l["risk_score"] for l in links), default=0) / 100
    url_flagged = max_link >= 0.5
    final = p
    if url_flagged:  # a clearly malicious embedded link raises the overall risk (documented in docs/MODEL.md)
        final = min(1.0, p + (max_link - 0.5) * 0.6)
        indicators.append({
            "name": "embedded_url_model", "label": "Malicious-looking link", "source": "url-model",
            "description": f"A link in the text was rated {round(max_link * 100)}/100 by the URL model, which raises the overall risk.",
            "value": round(max_link, 3), "impact": round((final - p) * 100, 1), "direction": "increase"})
    score = round(final * 100, 1)
    verdict = verdict_for(score)

    flags, spans = find_rule_flags(text)
    for l in links:
        if l["risk_score"] >= SAFE_MAX:
            flags.append({"category": "suspicious_link", "label": "Suspicious link", "severity": "high" if l["risk_score"] >= HIGH_MIN else "medium",
                          "why": "This link looks risky: " + (", ".join(l["top_reasons"]) or "see URL analysis"), "matches": [l["defanged"]], "count": 1})
            spans.append({"start": l["start"], "end": l["end"], "text": text[l["start"]:l["end"]], "category": "suspicious_link"})
    highlights = [dict(h, source="model") for h in res["highlights"]] + [dict(s, source="rules", weight=0) for s in spans]
    highlights = merge_spans(highlights)  # on overlap, rule-based spans win (they carry readable categories)
    cats = {f["category"] for f in flags}
    return {
        "input_type": kind, "risk_score": score, "verdict": verdict, "confidence": round(res["confidence"] * 100, 1),
        "phishing_probability": round(final, 4), "defanged": None, "indicators": indicators, "impact_unit": res["impact_unit"],
        "rule_flags": flags, "highlights": highlights, "links": links,
        "recommendations": recommendations(kind, verdict, cats, url_flagged),
        "model": _model_block(kind), "limitations": LIMITATIONS,
        "details": {"vocabulary_coverage": res["coverage"], "text_model_probability": round(p, 4)},
    }
