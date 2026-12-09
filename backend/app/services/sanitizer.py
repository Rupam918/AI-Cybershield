"""
Input validation & sanitisation.

* Control characters are stripped, lengths are capped.
* Secrets that users might paste (OTPs, card numbers, Aadhaar numbers, password values) are
  REDACTED before analysis and before anything is stored -> CyberShield never keeps real credentials.
* URLs are validated syntactically only. They are NEVER fetched/resolved (no SSRF surface).
"""
import re
import unicodedata

from fastapi import HTTPException

from .. import config

_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f​-‏‪-‮⁦-⁩]")
_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
_AADHAAR = re.compile(r"(?<!\d)\d{4}\s\d{4}\s\d{4}(?!\d)")
_OTP_NEAR = re.compile(r"(?i)((?:otp|pin|cvv|cvc|passcode|verification code|security code|code)\D{0,20})(\d{4,8})(?!\d)")
_OTP_BEFORE = re.compile(r"(?i)(?<![\d.])(\d{4,8})(?!\d)(\s+(?:is|as)\s+(?:your|the)\s+(?:otp|code|pin|one[- ]time))")
_PWD = re.compile(r"(?i)\b(password|passwd|pwd|passcode)\s*(?:is|=|:)\s*(\S+)")


def _x(m_digits: str) -> str:
    return "X" * len(m_digits)


def redact_sensitive(text: str) -> tuple[str, int]:
    count = 0

    def sub(pattern, repl):
        nonlocal count
        text_new, n = pattern.subn(repl, text_holder[0])
        text_holder[0] = text_new
        count += n

    text_holder = [text]
    sub(_PWD, lambda m: f"{m.group(1)}: [REDACTED]")
    sub(_AADHAAR, "XXXX XXXX XXXX")
    sub(_CARD, lambda m: re.sub(r"\d", "X", m.group(0)) if len(re.sub(r"\D", "", m.group(0))) >= 13 else m.group(0))
    sub(_OTP_NEAR, lambda m: m.group(1) + _x(m.group(2)))
    sub(_OTP_BEFORE, lambda m: _x(m.group(1)) + m.group(2))
    return text_holder[0], count


def clean_text(raw: str, min_len: int = 3) -> tuple[str, int]:
    if not isinstance(raw, str):
        raise HTTPException(422, "Input must be text.")
    t = unicodedata.normalize("NFC", raw)
    t = _CTRL.sub("", t).replace("\r\n", "\n").strip()
    if len(t) < min_len:
        raise HTTPException(422, f"Please provide at least {min_len} characters.")
    if len(t) > config.MAX_TEXT_LEN:
        raise HTTPException(422, f"Input too long (max {config.MAX_TEXT_LEN} characters).")
    return redact_sensitive(t)


def clean_url(raw: str) -> tuple[str, bool]:
    """Return (normalised_url, scheme_was_assumed). Raises 422 for unusable input."""
    if not isinstance(raw, str):
        raise HTTPException(422, "URL must be text.")
    u = _CTRL.sub("", raw).strip()
    if not u:
        raise HTTPException(422, "Please enter a URL.")
    if len(u) > config.MAX_URL_LEN:
        raise HTTPException(422, f"URL too long (max {config.MAX_URL_LEN} characters).")
    if re.search(r"\s", u):
        raise HTTPException(422, "URL must not contain spaces or line breaks.")
    m = re.match(r"^([a-zA-Z][a-zA-Z0-9+.-]*):", u)
    assumed = False
    if m and re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", u):
        if m.group(1).lower() not in ("http", "https", "ftp"):
            raise HTTPException(422, "Only http, https and ftp links can be analysed.")
    elif m and m.group(1).lower() in ("javascript", "data", "file", "vbscript", "blob", "mailto", "tel"):
        raise HTTPException(422, f"'{m.group(1).lower()}:' links are not supported - paste a normal web address.")
    else:
        u, assumed = "https://" + u.lstrip("/"), True
    host = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", "", u).split("/")[0].split("?")[0].split("#")[0].rsplit("@", 1)[-1]
    host = host.split(":")[0] if not host.startswith("[") else host
    if not host or ("." not in host and not host.startswith("[")) or len(host) > 253:
        raise HTTPException(422, "That does not look like a valid web address.")
    return u, assumed
