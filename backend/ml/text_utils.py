"""Tokenisation, link extraction and annotation lexicons for email / SMS analysis.

The tokenizer is shared by the TF-IDF vectoriser (training and inference) and the
highlighter, so a highlighted phrase is *exactly* what the model saw.
"""
from __future__ import annotations

import re

_TLDS = (
    "com|net|org|in|xyz|top|info|co|ly|me|link|online|site|club|live|click|icu|shop|app|io|biz|us|cc|tk|vip|"
    "cyou|support|help|work|gl|to|page|co\\.in|gov\\.in"
)

MASTER = re.compile(
    r"""
    (?P<url>(?:https?://|www\.)[^\s<>"')\]]+)
  | (?P<email>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)
  | (?P<domain>\b(?:[a-z0-9-]+\.)+(?:""" + _TLDS + r""")\b(?:/[^\s<>"')\]]*)?)
  | (?P<cur>[₹$€£%])
  | (?P<num>\d[\d,.]*)
  | (?P<word>[^\W\d_][\w']*)
    """,
    re.I | re.X,
)

_TRAIL = ".,;:!?)]}'\""


def tokenize_with_spans(text: str) -> list[tuple[str, int, int, str]]:
    """Return [(normalised_token, start, end, kind)] over the *original* text."""
    out = []
    for m in MASTER.finditer(text):
        kind = m.lastgroup
        s, e = m.start(), m.end()
        raw = m.group()
        if kind in ("url", "domain"):
            stripped = raw.rstrip(_TRAIL)
            e = s + len(stripped)
            out.append(("urltoken", s, e, "url"))
        elif kind == "email":
            out.append(("emailtoken", s, e, "email"))
        elif kind == "cur":
            out.append(("percent" if raw == "%" else "currency", s, e, "cur"))
        elif kind == "num":
            digits = re.sub(r"\D", "", raw)
            tok = "longnum" if len(digits) >= 6 else "num4" if len(digits) >= 4 else "smallnum"
            out.append((tok, s, s + len(raw.rstrip(".,")), "num"))
        else:
            out.append((raw.lower().rstrip("'"), s, e, "word"))
    return out


def tokenizer(text: str) -> list[str]:
    """Module-level so scikit-learn pipelines containing it can be pickled."""
    return [t for t, _, _, _ in tokenize_with_spans(text)]


def extract_urls(text: str, limit: int = 10) -> list[str]:
    seen, urls = set(), []
    for tok, s, e, kind in tokenize_with_spans(text):
        if kind == "url":
            u = text[s:e]
            if u.lower() not in seen:
                seen.add(u.lower())
                urls.append(u)
            if len(urls) >= limit:
                break
    return urls


def sender_domain(text: str) -> str | None:
    """Domain of the From: header when the pasted email includes headers."""
    m = re.search(r"^\s*from\s*:\s*.*?[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", text, re.I | re.M)
    return m.group(1).lower() if m else None


# ---- Annotation lexicon -----------------------------------------------------
# These categories only *label* phrases for human readers.  They do NOT affect
# the score: the score comes from the trained TF-IDF + logistic-regression model.
LEXICON: dict[str, re.Pattern] = {
    "Urgency / pressure": re.compile(r"urgent|immediate|asap|within \w+ (?:hours?|minutes?|days?)|expires?|today|tonight|now|last chance|final|hurry|quickly|deadline|act fast", re.I),
    "Credential / OTP request": re.compile(r"password|passcode|\botp\b|\bpin\b|cvv|verify|verification|confirm|log ?in|sign ?in|credentials|card (?:number|details)|account (?:number|details)|aadhaar|\bpan\b|upi|share|enter|details|update", re.I),
    "Threat / consequence": re.compile(r"suspend|blocked|block|closed|close|disconnect|terminate|deactivat|legal|penalty|locked|limited|restrict|permanent|arrest", re.I),
    "Fake reward / offer": re.compile(r"won|winner|prize|congratulations|lottery|reward|free|cashback|gift|bonus|selected|claim|jackpot|offer|earn|double", re.I),
    "Financial request": re.compile(r"refund|payment|transfer|wire|fee|loan|invoice|bank|bitcoin|crypto|currency|\bkyc\b|tax|charge", re.I),
    "Impersonation": re.compile(r"dear (?:customer|user|member|client)|support team|security team|helpdesk|department|official|ceo|director|officer|kbc|customer care|mum|mom|dad", re.I),
    "Suspicious link": re.compile(r"^urltoken$", re.I),
}


def categorize(phrase: str, kind_hint: str | None = None) -> str:
    if kind_hint == "url":
        return "Suspicious link"
    for name, rx in LEXICON.items():
        if name != "Suspicious link" and rx.search(phrase):
            return name
    return "Model-flagged term"


def lexicon_summary(text: str) -> dict[str, int]:
    """Count lexicon matches per category over the whole text (annotation only)."""
    counts = {}
    for name, rx in LEXICON.items():
        if name == "Suspicious link":
            continue
        n = len(rx.findall(text))
        if n:
            counts[name] = n
    n_links = len(extract_urls(text, limit=50))
    if n_links:
        counts["Suspicious link"] = n_links
    return counts
