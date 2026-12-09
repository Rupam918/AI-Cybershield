"""
URL feature extraction for the AI CyberShield URL model.

SAFETY: everything here is *static, lexical analysis* of the URL string.
No network request is ever made (no DNS, no HTTP fetch, no redirect following),
which is also how the project avoids SSRF and accidental contact with malicious hosts.
"""
from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from difflib import SequenceMatcher
from urllib.parse import urlsplit

SUSPICIOUS_TLDS = {
    "xyz", "top", "tk", "ml", "ga", "cf", "gq", "click", "link", "zip", "mov", "work",
    "support", "country", "stream", "download", "loan", "men", "win", "bid", "icu",
    "cyou", "buzz", "rest", "fit", "monster", "cam", "surf", "quest", "cfd", "sbs",
}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly",
    "rb.gy", "shorturl.at", "tiny.cc", "rebrand.ly", "s.id", "t.ly", "bl.ink",
}
KEYWORDS = [
    "login", "signin", "sign-in", "verify", "verification", "secure", "security", "update",
    "account", "bank", "confirm", "password", "passwd", "wallet", "kyc", "otp", "billing",
    "payment", "invoice", "recover", "unlock", "suspend", "alert", "support", "helpdesk",
    "webscr", "authenticate", "validate", "refund", "reward", "claim", "free", "bonus",
    "prize", "lucky",
]
# brand -> official registered domains (used to spot impersonation of well-known brands)
BRANDS: dict[str, set[str]] = {
    "paypal": {"paypal.com"},
    "google": {"google.com", "google.co.in", "gmail.com", "youtube.com"},
    "amazon": {"amazon.com", "amazon.in", "amazon.co.uk"},
    "microsoft": {"microsoft.com", "live.com", "office.com", "outlook.com"},
    "apple": {"apple.com", "icloud.com"},
    "facebook": {"facebook.com", "fb.com"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com", "whatsapp.net"},
    "netflix": {"netflix.com"},
    "linkedin": {"linkedin.com"},
    "dropbox": {"dropbox.com"},
    "github": {"github.com", "github.io"},
    "flipkart": {"flipkart.com"},
    "paytm": {"paytm.com"},
    "phonepe": {"phonepe.com"},
    "hdfcbank": {"hdfcbank.com"},
    "icici": {"icicibank.com", "icici.com"},
    "axisbank": {"axisbank.com"},
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com"},
    "irctc": {"irctc.co.in"},
    "incometax": {"incometax.gov.in", "incometaxindia.gov.in"},
    "aadhaar": {"uidai.gov.in"},
    "fedex": {"fedex.com"},
    "dhl": {"dhl.com"},
    "ebay": {"ebay.com"},
    "outlook": {"outlook.com", "office.com", "live.com"},
}
SECOND_LEVELS = {"co", "com", "org", "net", "gov", "edu", "ac", "nic", "res"}
RISKY_EXT = (".exe", ".zip", ".apk", ".scr", ".jar", ".msi", ".bat", ".js", ".vbs", ".dmg")

FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "query_length", "dot_count",
    "hyphen_count_host", "digit_count_host", "digit_ratio", "subdomain_count", "is_ip",
    "has_at", "is_https", "nonstandard_port", "special_char_count", "param_count",
    "has_punycode", "suspicious_tld", "is_shortener", "keyword_count", "keyword_in_host",
    "brand_in_domain_mismatch", "leet_substitution", "near_brand_match", "brand_in_subdomain",
    "brand_in_path", "host_entropy", "longest_host_token", "path_depth", "sld_length",
    "tld_length", "hex_encoded_count", "double_slash_path", "risky_extension",
    "https_in_host", "embedded_url",
]

# name -> (label, why it raises risk, why it lowers risk)
FEATURE_INFO: dict[str, tuple[str, str, str]] = {
    "url_length": ("URL length", "The URL is unusually long ({v} characters). Attackers hide the real destination in long strings.", "The URL has a normal, short length."),
    "host_length": ("Hostname length", "The hostname is very long ({v} characters), typical of stacked fake subdomains.", "The hostname has a normal length."),
    "path_length": ("Path length", "The URL path is very long ({v} characters).", "The URL path is short and simple."),
    "query_length": ("Query-string length", "A very long query string ({v} characters) is often used to carry tracking or redirect data.", "No long query string."),
    "dot_count": ("Number of dots", "The URL contains many dots ({v}), suggesting multiple nested subdomains.", "Few dots in the URL, like a normal domain."),
    "hyphen_count_host": ("Hyphens in hostname", "The hostname has {v} hyphens. Phishing domains often chain words with hyphens (e.g. secure-login-bank).", "No unusual hyphenation in the hostname."),
    "digit_count_host": ("Digits in hostname", "The hostname contains {v} digits, which is uncommon for trusted brands.", "The hostname contains no/few digits."),
    "digit_ratio": ("Digit ratio", "A high share of the URL is digits.", "Digits make up a normal share of the URL."),
    "subdomain_count": ("Subdomain depth", "The URL has {v} subdomain levels. Deep subdomain chains are used to imitate real brands.", "Few or no subdomains."),
    "is_ip": ("IP address instead of domain", "The host is a raw IP address instead of a domain name. Legitimate services almost never do this.", "Uses a normal domain name rather than a raw IP."),
    "has_at": ("'@' symbol in URL", "The URL contains '@'. Everything before '@' is ignored by browsers, a classic trick to disguise the real host.", "No '@' trick in the URL."),
    "is_https": ("No HTTPS", "The link does not use HTTPS, so traffic is unencrypted and the site has no TLS identity.", "Uses HTTPS (note: phishing sites can use HTTPS too)."),
    "nonstandard_port": ("Non-standard port", "The URL uses an unusual network port.", "Uses the default web port."),
    "special_char_count": ("Special characters", "The URL has many special characters ({v}) such as %, =, & or ?.", "Few special characters."),
    "param_count": ("Query parameters", "The URL carries many query parameters ({v}).", "Few or no query parameters."),
    "has_punycode": ("Punycode / IDN domain", "The domain uses punycode (xn--), which can disguise look-alike (homograph) characters.", "No internationalised look-alike characters."),
    "suspicious_tld": ("Risky top-level domain", "The domain ends in a TLD frequently abused for throw-away phishing sites.", "The top-level domain is not commonly abused."),
    "is_shortener": ("URL shortener", "A link shortener hides the real destination. We never follow it, so the target is unknown.", "Not a URL-shortener link."),
    "keyword_count": ("Sensitive keywords", "The URL contains {v} sensitive keywords (login, verify, secure, account, update …) used to lure victims.", "Few sensitive keywords in the URL."),
    "keyword_in_host": ("Keywords in hostname", "Sensitive keywords appear inside the hostname itself, not just the path.", "Hostname is free of lure keywords."),
    "brand_in_domain_mismatch": ("Brand name in unofficial domain", "A well-known brand name appears in a domain the brand does not own (impersonation).", "No brand impersonation detected in the domain."),
    "leet_substitution": ("Look-alike character substitution", "The domain imitates a brand using look-alike characters (0 for o, 1 for l …).", "No character-substitution trick detected."),
    "near_brand_match": ("Near-match to a known brand", "The domain is a near-miss spelling of a well-known brand (typosquatting).", "Domain is not a near-miss of a known brand."),
    "brand_in_subdomain": ("Brand used as a subdomain", "A brand name is used as a subdomain of an unrelated domain (e.g. paypal.example.xyz).", "No brand used as a decoy subdomain."),
    "brand_in_path": ("Brand name in URL path", "A brand name appears in the path of an unrelated domain.", "No brand name used as decoy in the path."),
    "host_entropy": ("Random-looking hostname", "The hostname looks random/machine-generated (high character entropy).", "Hostname looks like natural words."),
    "longest_host_token": ("Long hostname word", "The hostname contains a very long unbroken word, often auto-generated.", "Hostname words are a normal length."),
    "path_depth": ("Path depth", "The path is nested very deeply ({v} levels).", "Shallow path structure."),
    "sld_length": ("Domain-name length", "The registered domain name is unusually long ({v} characters).", "Domain name has a typical length."),
    "tld_length": ("TLD length", "Unusual top-level-domain length.", "Typical TLD length."),
    "hex_encoded_count": ("Percent-encoded characters", "The URL contains {v} percent-encoded sequences (%XX), commonly used to obfuscate content.", "No obfuscating encoding."),
    "double_slash_path": ("Double slash in path", "A '//' inside the path can indicate an embedded redirect.", "No path-redirect pattern."),
    "risky_extension": ("Executable/archive download", "The URL points to a file type often used to deliver malware (.exe, .apk, .zip …).", "Does not point to an executable download."),
    "https_in_host": ("'https' inside hostname", "The word 'http(s)' appears inside the hostname to fake a secure connection.", "No fake-security token in the hostname."),
    "embedded_url": ("Embedded second URL", "The path or query embeds another URL (redirect chain).", "No embedded redirect target."),
}


def entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = Counter(s)
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def split_url(url: str) -> dict:
    """Safely parse a URL into parts. Never raises."""
    raw = url.strip()
    tmp = raw if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", raw) else "https://" + raw.lstrip("/")
    try:
        sp = urlsplit(tmp)
        host = (sp.hostname or "").lower().rstrip(".")
    except ValueError:
        sp = urlsplit("https://invalid.invalid")
        host = ""
    try:
        port = sp.port
    except ValueError:
        port = None
    return {
        "scheme": sp.scheme.lower(), "host": host, "port": port, "path": sp.path,
        "query": sp.query, "netloc": sp.netloc, "raw": raw,
    }


def is_ip_host(host: str) -> bool:
    h = host.strip("[]")
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return bool(re.fullmatch(r"0x[0-9a-f]+|\d{8,10}", h))


def registered_domain(host: str) -> tuple[str, str, str]:
    """Return (registered_domain, sld, subdomain_part) using a small offline heuristic."""
    if not host or is_ip_host(host):
        return host, host, ""
    labels = host.split(".")
    if len(labels) <= 2:
        return host, labels[0], ""
    if labels[-2] in SECOND_LEVELS and len(labels[-1]) == 2 and len(labels) >= 3:
        reg = ".".join(labels[-3:])
        return reg, labels[-3], ".".join(labels[:-3])
    reg = ".".join(labels[-2:])
    return reg, labels[-2], ".".join(labels[:-2])


def _leet(s: str, collapse: bool = False) -> str:
    if collapse:
        s = s.replace("rn", "m").replace("vv", "w")
    return s.translate(str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "@": "a", "!": "i"}))


def _contains(text: str, brand: str) -> bool:
    if not text:
        return False
    if len(brand) >= 5:
        return brand in text
    return brand in re.split(r"[^a-z0-9]+", text)


def brand_signals(reg: str, sld: str, subdomain: str, path_query: str, ip: bool) -> dict:
    out = {"mismatch": 0, "leet": 0, "near": 0, "sub": 0, "path": 0}
    n1, n2 = _leet(sld), _leet(sld, True)
    sub_n = _leet(subdomain)
    for brand, domains in BRANDS.items():
        if reg in domains:
            continue
        if not ip:
            if _contains(sld, brand):
                out["mismatch"] = 1
            elif _contains(n1, brand) or _contains(n2, brand):
                out["mismatch"] = 1
                out["leet"] = 1
            elif len(brand) >= 5 and 0.84 <= SequenceMatcher(None, sld.replace("-", ""), brand).ratio() < 1.0:
                out["near"] = 1
            if _contains(subdomain, brand):
                out["sub"] = 1
            elif subdomain and _contains(sub_n, brand):
                out["sub"] = 1
                out["leet"] = 1
        if _contains(path_query, brand):
            out["path"] = 1
    return out


def extract_features(url: str) -> dict[str, float]:
    p = split_url(url)
    host, path, query = p["host"], p["path"], p["query"]
    full = p["raw"]
    low = full.lower()
    ip = is_ip_host(host)
    reg, sld, sub = registered_domain(host)
    tld = host.rsplit(".", 1)[-1] if "." in host and not ip else ""
    sub_count = len([s for s in sub.split(".") if s]) if sub else 0
    kw_all = sum(1 for k in KEYWORDS if k in (host + path + query).lower())
    kw_host = sum(1 for k in KEYWORDS if k in host)
    tokens = [t for t in re.split(r"[.\-_]", host) if t]
    b = brand_signals(reg, sld, sub, (path + "?" + query).lower(), ip)
    f = {
        "url_length": len(full),
        "host_length": len(host),
        "path_length": len(path),
        "query_length": len(query),
        "dot_count": full.count("."),
        "hyphen_count_host": host.count("-"),
        "digit_count_host": sum(c.isdigit() for c in host),
        "digit_ratio": sum(c.isdigit() for c in full) / max(len(full), 1),
        "subdomain_count": sub_count,
        "is_ip": int(ip),
        "has_at": int("@" in p["netloc"] or "@" in full.split("?")[0]),
        "is_https": int(p["scheme"] == "https"),
        "nonstandard_port": int(p["port"] not in (None, 80, 443)),
        "special_char_count": sum(full.count(c) for c in "%=&?;~#"),
        "param_count": len([q for q in query.split("&") if q]),
        "has_punycode": int("xn--" in host),
        "suspicious_tld": int(tld in SUSPICIOUS_TLDS),
        "is_shortener": int(reg in SHORTENERS),
        "keyword_count": kw_all,
        "keyword_in_host": kw_host,
        "brand_in_domain_mismatch": b["mismatch"],
        "leet_substitution": b["leet"],
        "near_brand_match": b["near"],
        "brand_in_subdomain": b["sub"],
        "brand_in_path": b["path"],
        "host_entropy": entropy(host),
        "longest_host_token": max((len(t) for t in tokens), default=0),
        "path_depth": len([s for s in path.split("/") if s]),
        "sld_length": len(sld),
        "tld_length": len(tld),
        "hex_encoded_count": len(re.findall(r"%[0-9a-fA-F]{2}", full)),
        "double_slash_path": int("//" in path),
        "risky_extension": int(path.lower().endswith(RISKY_EXT)),
        "https_in_host": int("http" in host),
        "embedded_url": int(bool(re.search(r"https?(://|%3a%2f%2f)", (path + "?" + query).lower()))),
    }
    return {k: float(f[k]) for k in FEATURE_NAMES}


def vectorize(urls: list[str]):
    import numpy as np
    return np.array([[extract_features(u)[n] for n in FEATURE_NAMES] for u in urls], dtype=float)


def describe_feature(name: str, value: float, increases_risk: bool) -> tuple[str, str]:
    label, risky, safe = FEATURE_INFO[name]
    text = risky if increases_risk else safe
    v = int(value) if float(value).is_integer() else round(value, 2)
    return label, text.format(v=v)


def url_notes(url: str) -> list[dict]:
    """Deterministic heuristic checks shown *next to* (not instead of) the ML result."""
    p = split_url(url)
    host = p["host"]
    notes: list[dict] = []
    if is_ip_host(host):
        try:
            ipobj = ipaddress.ip_address(host.strip("[]"))
            if ipobj.is_private or ipobj.is_loopback or ipobj.is_link_local:
                notes.append({"severity": "info", "label": "Private/internal address",
                              "detail": "Points to a private or loopback address. CyberShield never connects to it (SSRF protection)."})
        except ValueError:
            notes.append({"severity": "high", "label": "Obfuscated IP address", "detail": "Host is written as a hex/decimal-encoded IP, a known obfuscation technique."})
    if "@" in p["netloc"]:
        shown = p["netloc"].split("@")[0]
        notes.append({"severity": "high", "label": "Misleading user-info", "detail": f"'{shown}' is only login info; the browser will actually connect to '{host}'."})
    if "xn--" in host:
        try:
            uni = host.encode("ascii").decode("idna")
        except Exception:
            uni = host
        notes.append({"severity": "high", "label": "Internationalised domain (IDN)", "detail": f"Displays as '{uni}'. Compare character by character with the real brand (homograph attack)."})
    if p["scheme"] == "http":
        notes.append({"severity": "medium", "label": "Unencrypted HTTP", "detail": "No TLS encryption. Never enter credentials on such pages."})
    if registered_domain(host)[0] in SHORTENERS:
        notes.append({"severity": "medium", "label": "Shortened link", "detail": "Destination hidden. CyberShield does not follow redirects, so the final target was not inspected."})
    if p["port"] not in (None, 80, 443):
        notes.append({"severity": "medium", "label": "Unusual port", "detail": f"Port {p['port']} is not a standard web port."})
    if len(host) > 253 or any(len(l) > 63 for l in host.split(".")):
        notes.append({"severity": "medium", "label": "Malformed hostname", "detail": "Hostname violates DNS length limits."})
    return notes


def defang(url: str) -> str:
    """Make a URL non-clickable (hxxp, [.]) so it is never opened by accident."""
    d = re.sub(r"^http", "hxxp", url.strip(), flags=re.I)
    d = re.sub(r"^ftp", "fxp", d, flags=re.I)
    host = split_url(url)["host"]
    if host:
        d = d.replace(host, host.replace(".", "[.]"), 1) if host in d else d
    return d
