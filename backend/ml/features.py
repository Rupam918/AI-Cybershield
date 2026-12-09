"""URL feature extraction for the phishing-URL classifier.

SAFETY: this module is purely *lexical*. It never resolves DNS, never opens a
socket and never fetches the submitted URL, so analysing a URL cannot trigger
SSRF, drive-by downloads or tracking pixels.
"""
from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from urllib.parse import parse_qs, unquote, urlsplit

MAX_URL_LEN = 2048


class InvalidURL(ValueError):
    """Raised when the submitted string cannot be analysed as an http(s) URL."""


SUSPICIOUS_TLDS = {
    "xyz", "top", "club", "online", "site", "click", "link", "live", "icu", "buzz",
    "work", "support", "rest", "fit", "cam", "tk", "ml", "ga", "cf", "gq", "monster",
    "cyou", "sbs", "vip", "loan", "zip", "mov", "bid", "download", "stream", "win",
    "review", "country", "kim", "party", "men", "date", "racing", "accountant",
}

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly",
    "cutt.ly", "shorturl.at", "rb.gy", "tiny.cc", "s.id", "t.ly", "lnkd.in", "shorte.st",
}

SENSITIVE_KEYWORDS = [
    "login", "signin", "sign-in", "log-in", "verify", "verification", "secure", "security",
    "account", "update", "confirm", "password", "passwd", "banking", "netbanking", "wallet",
    "billing", "support", "otp", "kyc", "suspend", "unlock", "recover", "validate",
    "authenticate", "refund", "claim", "reward", "prize", "gift", "bonus", "invoice",
]

RISKY_EXTENSIONS = (".exe", ".scr", ".apk", ".zip", ".rar", ".js", ".vbs", ".bat", ".msi", ".iso", ".jar", ".docm", ".xlsm")

# brand token -> official registered domains.  Used to detect *brand abuse*
# (brand name in the URL but the registered domain is not the real one).
BRANDS: dict[str, set[str]] = {
    "paypal": {"paypal.com", "paypal.me"},
    "google": {"google.com", "google.co.in", "gmail.com", "youtube.com", "goo.gl"},
    "microsoft": {"microsoft.com", "live.com", "office.com", "outlook.com", "microsoftonline.com", "office365.com"},
    "apple": {"apple.com", "icloud.com"},
    "amazon": {"amazon.com", "amazon.in", "amazon.co.uk", "amazonaws.com", "amzn.to"},
    "facebook": {"facebook.com", "fb.com", "fb.me"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com", "whatsapp.net"},
    "netflix": {"netflix.com"},
    "linkedin": {"linkedin.com"},
    "dropbox": {"dropbox.com"},
    "coinbase": {"coinbase.com"},
    "binance": {"binance.com"},
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com", "sbicard.com"},
    "hdfc": {"hdfcbank.com", "hdfc.com", "hdfclife.com"},
    "icici": {"icicibank.com", "icici.com"},
    "axis": {"axisbank.com"},
    "paytm": {"paytm.com", "paytm.in"},
    "phonepe": {"phonepe.com"},
    "flipkart": {"flipkart.com"},
    "irctc": {"irctc.co.in"},
    "fedex": {"fedex.com"},
    "dhl": {"dhl.com"},
    "wellsfargo": {"wellsfargo.com"},
    "chase": {"chase.com"},
    "incometax": {"incometax.gov.in", "incometaxindia.gov.in"},
}

LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b", "$": "s"})
SECOND_LEVEL = {"co", "com", "org", "net", "gov", "ac", "edu", "nic", "res"}


def normalize_url(raw: str) -> tuple[str, bool]:
    """Return (url, scheme_assumed).  Raises InvalidURL for unsafe/unsupported input."""
    if not isinstance(raw, str):
        raise InvalidURL("URL must be text.")
    url = "".join(ch for ch in raw if ch.isprintable()).strip()
    if not url:
        raise InvalidURL("Please enter a URL.")
    if len(url) > MAX_URL_LEN:
        raise InvalidURL(f"URL is too long (max {MAX_URL_LEN} characters).")
    if re.search(r"\s", url):
        raise InvalidURL("URL must not contain spaces.")
    m = re.match(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):(.*)$", url)
    assumed = False
    if m and m.group(1).lower() not in ("http", "https"):
        scheme, rest = m.group(1).lower(), m.group(2)
        dangerous = {"javascript", "data", "file", "ftp", "vbscript", "blob", "mailto", "tel", "intent", "about"}
        if scheme in dangerous or rest.startswith("//"):
            raise InvalidURL(f"Unsupported scheme '{scheme}:'. Only http and https links are analysed.")
        # Otherwise it was "host:port/..." typed without a scheme.
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url.lstrip("/")
        assumed = True
    try:
        parts = urlsplit(url)
        host = parts.hostname
        _ = parts.port
    except ValueError as exc:
        raise InvalidURL("URL is malformed.") from exc
    if not host or len(host) > 253:
        raise InvalidURL("URL has no valid host name.")
    return url, assumed


def registered_domain(host: str) -> str:
    """Approximate registrable domain (no public-suffix list dependency)."""
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    if len(labels[-1]) == 2 and labels[-2] in SECOND_LEVEL:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _entropy(s: str) -> float:
    if not s:
        return 0.0
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values())


def _is_ip_host(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return bool(re.fullmatch(r"\d{8,10}|0x[0-9a-f]{6,8}", host, re.I))


def _brand_hits(text: str) -> set[str]:
    hits = set()
    tokens = set(re.split(r"[^a-z0-9]+", text))
    for brand in BRANDS:
        if (len(brand) >= 5 and brand in text) or brand in tokens:
            hits.add(brand)
    return hits


def _lookalike(reg_domain: str) -> int:
    """1 if the domain label imitates a known brand (typosquat / leetspeak), else 0."""
    full_label = reg_domain.split(".")[0]
    if not full_label:
        return 0
    parts = {full_label, *[p for p in full_label.split("-") if p]}   # also test each hyphen-separated word
    for brand, official in BRANDS.items():
        if reg_domain in official or len(brand) < 5:
            continue
        candidates = set()
        for label in parts:
            candidates |= {label, label.translate(LEET), label.replace("rn", "m").translate(LEET), label.replace("vv", "w")}
        for cand in candidates:
            d = _levenshtein(cand, brand)
            if (cand == brand and cand not in parts) or (0 < d <= 1 and len(brand) >= 5):
                return 1
        # brand with an extra hyphen/word appended is handled by brand_abuse
    return 0


FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "query_length", "dots_in_host", "subdomain_count",
    "hyphens_in_host", "digit_ratio_host", "digit_ratio_url", "special_chars", "has_at_symbol",
    "is_ip_host", "nonstandard_port", "uses_https", "has_punycode", "non_ascii_host", "domain_entropy",
    "suspicious_tld", "keyword_hits", "brand_abuse", "brand_lookalike", "is_shortener",
    "double_slash_in_path", "path_depth", "tld_in_subdomain", "percent_encoded", "risky_extension",
    "embedded_url_in_query", "registered_domain_length", "long_digit_run",
]


def extract_url_features(url: str) -> dict[str, float]:
    """Compute the numeric feature vector for an already-normalised URL."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    raw_host = host
    non_ascii = int(any(ord(c) > 127 for c in host))
    if non_ascii:
        try:
            host = host.encode("idna").decode("ascii")
        except UnicodeError:
            pass
    path, query = unquote(parts.path or ""), unquote(parts.query or "")
    netloc = parts.netloc
    reg = registered_domain(host)
    labels = host.split(".")
    tld = labels[-1] if labels else ""
    subdomain_labels = labels[:-2] if len(labels) > 2 else []
    if len(labels) > 2 and len(labels[-1]) == 2 and labels[-2] in SECOND_LEVEL:
        subdomain_labels = labels[:-3]
    is_ip = _is_ip_host(host)
    host_and_path = (host + path).lower()
    brand_hits = _brand_hits(host_and_path)
    abuse = int(bool(brand_hits) and not is_ip and reg not in set().union(*(BRANDS[b] for b in brand_hits)))
    if is_ip and brand_hits:
        abuse = 1
    ext_path = path.lower().split("?")[0]
    qs = parse_qs(parts.query)
    embedded = int(any(re.match(r"^(https?:)?//", v, re.I) or v.lower().startswith("http") for vals in qs.values() for v in vals))
    default_port = {"http": 80, "https": 443}.get(parts.scheme, None)
    try:
        port = parts.port
    except ValueError:
        port = None
    domain_label = reg.split(".")[0]
    url_len = max(len(url), 1)
    host_len = max(len(host), 1)

    feats = {
        "url_length": float(len(url)),
        "host_length": float(len(host)),
        "path_length": float(len(path)),
        "query_length": float(len(query)),
        "dots_in_host": float(host.count(".")),
        "subdomain_count": float(len(subdomain_labels)),
        "hyphens_in_host": float(host.count("-")),
        "digit_ratio_host": sum(c.isdigit() for c in host) / host_len,
        "digit_ratio_url": sum(c.isdigit() for c in url) / url_len,
        "special_chars": float(sum(url.count(c) for c in "@?&=_%~#")),
        "has_at_symbol": float("@" in netloc),
        "is_ip_host": float(is_ip),
        "nonstandard_port": float(port is not None and port != default_port),
        "uses_https": float(parts.scheme == "https"),
        "has_punycode": float("xn--" in host),
        "non_ascii_host": float(bool(non_ascii)),
        "domain_entropy": _entropy(domain_label),
        "suspicious_tld": float(tld in SUSPICIOUS_TLDS),
        "keyword_hits": float(sum(k in (host + path + query).lower() for k in SENSITIVE_KEYWORDS)),
        "brand_abuse": float(abuse),
        "brand_lookalike": float(_lookalike(reg) if not is_ip else 0),
        "is_shortener": float(reg in SHORTENERS),
        "double_slash_in_path": float("//" in (parts.path or "")),
        "path_depth": float(len([p for p in (parts.path or "").split("/") if p])),
        "tld_in_subdomain": float(any(l in ("com", "net", "org", "gov", "edu", "co", "in") for l in subdomain_labels)),
        "percent_encoded": float(url.count("%")),
        "risky_extension": float(ext_path.endswith(RISKY_EXTENSIONS)),
        "embedded_url_in_query": float(embedded),
        "registered_domain_length": float(len(reg)),
        "long_digit_run": float(bool(re.search(r"\d{5,}", host))),
    }
    return {k: feats[k] for k in FEATURE_NAMES}


def private_or_local_host(url: str) -> bool:
    """True when the host is loopback/private/link-local (useful as a warning, never fetched)."""
    host = (urlsplit(url).hostname or "").lower()
    if host in ("localhost",) or host.endswith((".local", ".internal", ".localhost")):
        return True
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
    except ValueError:
        return False


def _yn(v):  # tiny helper for templates
    return "yes" if v else "no"


# Human readable explanation for each feature: (title, text-for-value)
FEATURE_INFO = {
    "url_length": ("Unusually long URL", lambda v: f"The URL is {int(v)} characters long; long URLs are often used to hide the real destination."),
    "host_length": ("Long host name", lambda v: f"The host name is {int(v)} characters long."),
    "path_length": ("Long path", lambda v: f"The URL path is {int(v)} characters long."),
    "query_length": ("Long query string", lambda v: f"The query string is {int(v)} characters long and may carry tracking or redirect data."),
    "dots_in_host": ("Many dots in host", lambda v: f"The host name contains {int(v)} dots (deeply nested sub-domains)."),
    "subdomain_count": ("Stacked sub-domains", lambda v: f"{int(v)} sub-domain level(s) precede the main domain; attackers stack sub-domains to look official."),
    "hyphens_in_host": ("Hyphens in domain", lambda v: f"The host contains {int(v)} hyphen(s); phishing domains often chain words like 'secure-login-verify'."),
    "digit_ratio_host": ("Digits inside host name", lambda v: f"{v*100:.0f}% of the host name is digits."),
    "digit_ratio_url": ("Many digits in URL", lambda v: f"{v*100:.0f}% of the URL is digits."),
    "special_chars": ("Many special characters", lambda v: f"The URL has {int(v)} special characters (@ ? & = _ % ~ #)."),
    "has_at_symbol": ("'@' symbol in URL", lambda v: "An '@' in the address makes the browser ignore everything before it - a classic trick to disguise the real host."),
    "is_ip_host": ("IP address instead of domain", lambda v: "The link points to a raw IP address rather than a registered domain name."),
    "nonstandard_port": ("Non-standard port", lambda v: "The URL uses an unusual network port."),
    "uses_https": ("Uses HTTPS", lambda v: "The link uses HTTPS (note: many phishing sites also use HTTPS, so this is only a weak signal)." if v else "The link does not use HTTPS, so traffic is unencrypted."),
    "has_punycode": ("Punycode / IDN domain", lambda v: "The domain uses punycode (xn--), which can disguise look-alike Unicode characters."),
    "non_ascii_host": ("Non-ASCII characters in host", lambda v: "The host contains non-ASCII characters that may imitate Latin letters (homograph attack)."),
    "domain_entropy": ("Random-looking domain", lambda v: f"The domain name has high character randomness (entropy {v:.2f}), typical of auto-generated domains."),
    "suspicious_tld": ("Risky top-level domain", lambda v: "The domain ends in a TLD that is frequently abused for throw-away phishing sites."),
    "keyword_hits": ("Sensitive keywords", lambda v: f"The URL contains {int(v)} sensitive keyword(s) such as login, verify, secure, account or update."),
    "brand_abuse": ("Brand name on unofficial domain", lambda v: "A well-known brand name appears in the URL, but the registered domain does not belong to that brand."),
    "brand_lookalike": ("Look-alike (typosquatted) domain", lambda v: "The domain closely imitates a known brand (character swaps such as 0 for o, 1 for l, or rn for m)."),
    "is_shortener": ("URL shortener", lambda v: "A link shortener hides the final destination; it cannot be judged until expanded safely."),
    "double_slash_in_path": ("Double slash in path", lambda v: "A '//' inside the path is sometimes used for redirect tricks."),
    "path_depth": ("Deep path", lambda v: f"The path has {int(v)} folder levels."),
    "tld_in_subdomain": ("Domain suffix used as sub-domain", lambda v: "A label like '.com' appears in the sub-domain (e.g. paypal.com.evil.xyz) to fake a trusted domain."),
    "percent_encoded": ("Percent-encoded characters", lambda v: f"The URL contains {int(v)} percent-encoded characters, sometimes used to obfuscate content."),
    "risky_extension": ("Executable / archive download", lambda v: "The URL points to a file type commonly used to deliver malware."),
    "embedded_url_in_query": ("Redirect to another URL", lambda v: "A second URL is embedded in the query string (open-redirect style link)."),
    "registered_domain_length": ("Long registered domain", lambda v: f"The main domain name is {int(v)} characters long."),
    "long_digit_run": ("Long digit sequence in host", lambda v: "The host name contains a long run of digits, typical of generated domains."),
}
