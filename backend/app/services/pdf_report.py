"""PDF scan-report generator (ReportLab). Generated in memory; nothing suspicious is ever rendered as a live link."""
import io
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

VERDICT_COLORS = {"Safe": "#059669", "Suspicious": "#d97706", "High Risk": "#dc2626"}
NAVY = colors.HexColor("#0b1b3a")


def _t(s) -> str:
    """Escape for ReportLab Paragraph and make it encodable in the built-in Helvetica font."""
    s = str(s).encode("cp1252", "replace").decode("cp1252")
    return escape(s)


def build_pdf(scan: dict) -> bytes:
    r = scan["report"]
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title=f"AI CyberShield Report #{scan['id']}", author="AI CyberShield")
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], textColor=NAVY, fontSize=20, alignment=0, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=NAVY, fontSize=12.5, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8, leading=10.5, textColor=colors.HexColor("#475569"))
    mono = ParagraphStyle("m", parent=body, fontName="Courier", fontSize=8.5, leading=11, backColor=colors.HexColor("#f1f5f9"), borderPadding=4)

    vc = colors.HexColor(VERDICT_COLORS.get(r["verdict"], "#334155"))
    kind = {"url": "URL", "email": "Email", "sms": "SMS / Message"}[r["input_type"]]
    when = scan["created_at"].replace("T", " ").replace("Z", " UTC")
    el = [Paragraph("AI CyberShield - Threat Analysis Report", h1),
          Paragraph(f"Report #{scan['id']} &nbsp;|&nbsp; {_t(kind)} scan &nbsp;|&nbsp; {_t(when)} &nbsp;|&nbsp; generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", small),
          HRFlowable(width="100%", color=NAVY, thickness=1.2, spaceBefore=4, spaceAfter=8)]

    summary = Table([[Paragraph(f"<font color='white'><b>{_t(r['verdict']).upper()}</b></font>", ParagraphStyle("v", parent=body, fontSize=15, alignment=1)),
                      Paragraph(f"<b>Risk score</b><br/><font size=18>{r['risk_score']:.0f}</font> / 100", body),
                      Paragraph(f"<b>Detection confidence</b><br/><font size=18>{r['confidence']:.0f}</font> %", body)]],
                    colWidths=[55 * mm, 55 * mm, 60 * mm], rowHeights=[20 * mm])
    summary.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), vc), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#cbd5e1")), ("LINEAFTER", (0, 0), (1, 0), 0.5, colors.HexColor("#cbd5e1")),
                                 ("LEFTPADDING", (1, 0), (-1, -1), 10)]))
    el += [summary, Paragraph("Risk score = estimated likelihood of malicious intent. Confidence = how certain the model is about its own prediction (a separate measure).", small)]

    el.append(Paragraph("Analysed input", h2))
    if r["input_type"] == "url":
        el.append(Paragraph(_t(r.get("defanged") or scan["input_preview"]), mono))
        el.append(Paragraph("URL shown defanged (hxxp / [.]) so it cannot be clicked by accident. It was not visited.", small))
    else:
        el.append(Paragraph(_t(scan["input_preview"][:1500]).replace("\n", "<br/>"), mono))
        el.append(Paragraph("Sensitive values (OTP, card, password) are redacted before analysis and storage.", small))

    if r["indicators"]:
        el.append(Paragraph("Why this result? - model indicators", h2))
        rows = [["Indicator", "Effect", f"Impact ({r.get('impact_unit', '')})"]]
        for i in r["indicators"][:10]:
            rows.append([Paragraph(_t(i["label"]), body), "raises risk" if i["direction"] == "increase" else "lowers risk", f"{i['impact']:+.1f}"])
        t = Table(rows, colWidths=[85 * mm, 35 * mm, 50 * mm], repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTSIZE", (0, 0), (-1, -1), 9),
                               ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")])]))
        el.append(t)

    if r["rule_flags"]:
        el.append(Paragraph("Heuristic checks / social-engineering tactics", h2))
        for f in r["rule_flags"]:
            ex = (" - e.g. " + ", ".join(f["matches"][:3])) if f.get("matches") else ""
            el.append(Paragraph(f"<b>{_t(f['label'])}</b> [{_t(f['severity'])}]{_t(ex)}<br/><font size=8 color='#475569'>{_t(f['why'])}</font>", body))
            el.append(Spacer(1, 2))
    if r.get("links"):
        el.append(Paragraph("Links found in the message", h2))
        for l in r["links"]:
            el.append(Paragraph(f"{_t(l['defanged'])} - <b>{_t(l['verdict'])}</b> ({l['risk_score']:.0f}/100)", body))

    el.append(Paragraph("Recommended actions", h2))
    for rec in r["recommendations"]:
        el.append(Paragraph("&bull; " + _t(rec), body))

    m = r["model"]
    el.append(Paragraph("Model & limitations", h2))
    el.append(Paragraph(f"Model: {_t(m['name'])} (v{_t(m['version'])}). Training data: {_t(m['data_source'])}.", small))
    if m.get("demo_mode"):
        el.append(Paragraph(f"<b>DEMO MODE:</b> {_t(m.get('notice', ''))}", small))
    el.append(Paragraph(_t(r["limitations"]), small))
    doc.build(el)
    return buf.getvalue()
