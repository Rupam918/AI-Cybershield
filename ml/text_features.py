"""
NLP preprocessing + stylometric features for the email / SMS models.

The TF-IDF vectoriser itself lives in the scikit-learn Pipeline (see train.py);
this module provides the picklable helpers that the Pipeline uses.
"""
from __future__ import annotations

import math
import re

import numpy as np

URL_RE = re.compile(
    r"(?i)(?<![@\w.-])((?:https?://|www\.)[^\s<>\"'()]+|(?:[a-z0-9][a-z0-9-]*\.)+"
    r"(?:com|net|org|info|xyz|top|ly|in|co|io|tk|ml|ga|cf|click|link|live|online|site|shop|app|me|us|ru|cn|biz)\b"
    r"(?:/[^\s<>\"'()]*)?)"
)
MONEY_RE = re.compile(r"(?i)(?:[₹$€£]\s?\d[\d,\.]*|\b(?:rs|inr|usd)\.?\s?\d[\d,\.]*)")
NUM_RE = re.compile(r"(?i)\bx{4,}\b|\d{3,}")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s-]?)?(?:\d{10}|\d{3}[\s-]\d{3}[\s-]\d{4})(?!\d)")

STAT_NAMES = [
    "stat_url_count", "stat_exclamations", "stat_uppercase_ratio", "stat_digit_ratio",
    "stat_log_length", "stat_money_mentions", "stat_phone_numbers",
    "stat_question_marks",
]
STAT_LABELS = {
    "stat_url_count": "Contains link(s)",
    "stat_exclamations": "Many exclamation marks",
    "stat_uppercase_ratio": "High share of UPPERCASE letters",
    "stat_digit_ratio": "High share of digits",
    "stat_log_length": "Message length",
    "stat_money_mentions": "Mentions money amounts",
    "stat_phone_numbers": "Contains phone number",
    "stat_question_marks": "Question marks",
}


def extract_urls(text: str) -> list[tuple[str, int, int]]:
    """Return [(url, start, end)] found in text. Links are only *extracted*, never opened."""
    out = []
    for m in URL_RE.finditer(text):
        raw = m.group(0)
        stripped = raw.rstrip(".,;:!?)]}>")
        out.append((stripped, m.start(), m.start() + len(stripped)))
    return out


def preprocess_text(text: str) -> str:
    """Lower-case and replace volatile tokens (URLs, amounts, long numbers) with placeholders."""
    t = str(text).lower()
    t = URL_RE.sub(" urltoken ", t)
    t = MONEY_RE.sub(" moneytoken ", t)
    t = NUM_RE.sub(" numtoken ", t)
    return t


def text_stats(texts) -> np.ndarray:
    rows = []
    for t in texts:
        t = str(t)
        letters = [c for c in t if c.isalpha()]
        rows.append([
            len(URL_RE.findall(t)),
            min(t.count("!"), 10),
            (sum(c.isupper() for c in letters) / len(letters)) if letters else 0.0,
            sum(c.isdigit() for c in t) / max(len(t), 1),
            math.log1p(len(t)),
            len(MONEY_RE.findall(t)),
            len(PHONE_RE.findall(t)),
            min(t.count("?"), 10),
        ])
    return np.array(rows, dtype=float)


def damp(X):
    """Down-weight the stylometric block so word/phrase evidence stays the main signal."""
    return X * 0.3
