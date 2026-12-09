"""Input sanitisation and sensitive-data redaction.

Redaction uses a *same-length* mask so character offsets of highlighted phrases stay
valid after masking.  Analysis runs on the original text in memory; only the masked
text is ever stored, returned in a report or written to a PDF.
"""
import re

MASK = "•"
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f​-‏‪-‮⁦-⁩]")

_VALUE = r"[A-Za-z0-9@#$%^&*!._\-]{4,}"
_KEYED = re.compile(
    r"(?i)\b(?:otp|one[- ]time[- ]password|verification code|security code|passcode|password|passwd|pwd|pin|cvv|cvc|code)\b"
    r"(?:\W{0,6}(?:is|was|:|=)?\W{0,6})(?P<v>(?=[A-Za-z0-9@#$%^&*!._\-]*\d)" + _VALUE + ")"
)
_CODE_BEFORE_KEYWORD = re.compile(r"(?i)\b(?P<v>\d{4,8})\b(?=[^.\n]{0,40}\b(?:otp|verification code|security code|passcode|pin)\b)")
_CARD = re.compile(r"\b(?P<v>(?:\d[ -]?){13,19})\b")
_AADHAAR = re.compile(r"\b(?P<v>\d{4}\s\d{4}\s\d{4})\b")
_URL_SECRET = re.compile(r"(?i)(?:[?&;](?:password|passwd|pwd|pass|otp|token|pin|session|sid|auth|key|secret|code)=)(?P<v>[^&#\s]+)")


def clean_text(value: str, max_len: int) -> str:
    """Strip control / bidi characters, normalise newlines, enforce max length."""
    value = _CONTROL.sub("", value.replace("\r\n", "\n").replace("\r", "\n"))
    return value.strip()[:max_len]


def redact(text: str) -> tuple[str, int]:
    count = 0
    for rx in (_KEYED, _CODE_BEFORE_KEYWORD, _CARD, _AADHAAR, _URL_SECRET):
        def repl(m, _rx=rx):
            nonlocal count
            count += 1
            a = m.start()
            s, e = m.span("v")
            return m.group()[: s - a] + MASK * (e - s) + m.group()[e - a:]
        text = rx.sub(repl, text)
    return text, count


def redact_result(result: dict, masked_text: str | None = None) -> dict:
    """Make sure nothing sensitive leaks through highlights / links of an analysis result."""
    if masked_text is not None:
        for h in result.get("highlights", []):
            h["text"] = masked_text[h["start"]:h["end"]]
    for link in result.get("links", []):
        link["url"] = redact(link["url"])[0]
    if "normalized_input" in result:
        result["normalized_input"] = redact(result["normalized_input"])[0]
    return result
