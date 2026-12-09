"""ML + feature-extraction tests, including the built-in sample test cases."""
import socket

import pytest

from app.samples import SAMPLES
from app.sanitize import redact
from ml.features import InvalidURL, extract_url_features, normalize_url
from ml.predict import analyzer, level_for
from ml.text_utils import extract_urls, tokenize_with_spans


def feats(u):
    return extract_url_features(normalize_url(u)[0])


# ---------------------------------------------------------------- URL features
def test_ip_host_and_at_symbol():
    assert feats("http://192.168.4.5/login")["is_ip_host"] == 1
    assert feats("http://3232235777/x")["is_ip_host"] == 1
    assert feats("https://www.google.com@evil.top/login")["has_at_symbol"] == 1
    assert feats("https://www.google.com/")["has_at_symbol"] == 0


def test_brand_abuse_vs_official():
    assert feats("http://paypal-secure-login.xyz/")["brand_abuse"] == 1
    assert feats("https://www.paypal.com/signin")["brand_abuse"] == 0
    assert feats("https://sbi.co.in/web/home")["brand_abuse"] == 0
    assert feats("http://sbi-kyc.in.net/")["brand_abuse"] == 1


def test_lookalike_punycode_shortener_tld():
    assert feats("http://paypa1.com/")["brand_lookalike"] == 1
    assert feats("http://amaz0n-support.top")["brand_lookalike"] == 1
    assert feats("https://xn--pypal-4ve.com")["has_punycode"] == 1
    assert feats("http://bit.ly/abc123")["is_shortener"] == 1
    assert feats("http://something.xyz")["suspicious_tld"] == 1
    assert feats("http://paypal.com.evil.xyz/")["tld_in_subdomain"] == 1


@pytest.mark.parametrize("bad", ["javascript:alert(1)", "data:text/html,<script>1</script>", "file:///etc/passwd", "ftp://x.com/a", "", "   ",
                                 "http://exa mple.com", "http://", "https://" + "a" * 2100 + ".com"])
def test_normalize_rejects_unsafe(bad):
    with pytest.raises(InvalidURL):
        normalize_url(bad)


def test_normalize_accepts_schemeless_and_port():
    assert normalize_url("example.com/a")[0] == "https://example.com/a"
    assert normalize_url("localhost:8000/x")[1] is True


# ---------------------------------------------------------------- scoring
def test_scores_and_levels():
    assert level_for(0) == "Safe" and level_for(34) == "Safe"
    assert level_for(35) == "Suspicious" and level_for(69) == "Suspicious"
    assert level_for(70) == "High Risk" and level_for(100) == "High Risk"


def _check(kind, sample):
    r = analyzer.analyze_url(sample["text"]) if kind == "url" else analyzer.analyze_text(sample["text"], kind)
    assert 0 <= r["risk_score"] <= 100 and 0 <= r["confidence"] <= 100
    return r


@pytest.mark.parametrize("kind", ["url", "email", "sms"])
def test_builtin_sample_cases(kind):
    """Every built-in sample must land on the expected side (safe vs unsafe)."""
    for s in SAMPLES[kind]:
        r = _check(kind, s)
        if s["expected"] == "safe":
            assert r["label"] == "Safe", f"{s['id']} {s['title']} scored {r['risk_score']}"
        else:
            assert r["label"] != "Safe", f"{s['id']} {s['title']} scored {r['risk_score']}"


def test_risk_and_confidence_are_separate():
    safe = analyzer.analyze_url("https://en.wikipedia.org/wiki/Phishing")
    bad = analyzer.analyze_url("http://paypa1-secure-login.xyz/verify.php")
    assert safe["risk_score"] < 20 and bad["risk_score"] > 80
    assert safe["confidence"] > 80 and bad["confidence"] > 80          # both decisive...
    assert safe["risk_score"] != safe["confidence"]                    # ...but not the same number


def test_url_explanation_contains_real_indicators():
    r = analyzer.analyze_url("http://paypal-secure-login.xyz/verify.php")
    ids = {i["id"] for i in r["indicators"] if i["impact"] == "increases"}
    assert {"brand_abuse", "suspicious_tld"} & ids
    assert r["model"]["demo_mode"] is True and "DEMO" in r["model"]["disclaimer"]


def test_text_highlights_offsets_match_text():
    t = SAMPLES["email"][0]["text"]
    r = analyzer.analyze_text(t, "email")
    assert r["highlights"], "expected highlighted phrases"
    for h in r["highlights"]:
        assert t[h["start"]:h["end"]] == h["text"]
    assert any(l["label"] == "High Risk" for l in r["links"])


def test_risky_link_only_raises_score():
    plain = analyzer.analyze_text("Please review the document when you can, thanks.", "email")
    with_link = analyzer.analyze_text("Please review the document when you can, thanks. http://paypa1-secure-login.xyz/verify.php", "email")
    assert with_link["risk_score"] >= plain["risk_score"]


def test_legit_otp_not_flagged_but_otp_request_is():
    legit = analyzer.analyze_text("482913 is your OTP for login to HDFC. Do not share it with anyone.", "sms")
    scam = analyzer.analyze_text("Your account is blocked. Share the OTP received on your mobile to reactivate now.", "sms")
    assert legit["label"] == "Safe" and scam["label"] == "High Risk"


def test_analysis_never_touches_network(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network access attempted during analysis!")
    monkeypatch.setattr(socket.socket, "connect", boom)
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    analyzer.analyze_url("http://169.254.169.254/latest/meta-data/")          # SSRF-style target
    analyzer.analyze_url("http://localhost:8080/admin")
    analyzer.analyze_text("click http://evil.top/x now", "sms")


def test_private_host_note():
    r = analyzer.analyze_url("http://127.0.0.1:8000/admin")
    assert any("private" in n.lower() for n in r["notes"])
    assert any("never" in n.lower() for n in r["notes"])


def test_tokenizer_and_links():
    toks = tokenize_with_spans("Pay Rs 5000 at http://x.top/a, now!")
    assert [t[0] for t in toks][:4] == ["pay", "rs", "num4", "at"]
    assert extract_urls("see http://x.top/a, and www.foo.com/bar.") == ["http://x.top/a", "www.foo.com/bar"]


# ---------------------------------------------------------------- redaction
def test_redaction_masks_secrets_same_length():
    for text, secret in [("your OTP is 482913", "482913"), ("my password: Hunter2024!", "Hunter2024!"), ("card 4111 1111 1111 1111 ok", "4111 1111 1111 1111"),
                         ("482913 is your OTP for login", "482913"), ("http://x.com/a?token=abcd1234&b=1", "abcd1234")]:
        out, n = redact(text)
        assert secret not in out and n >= 1 and len(out) == len(text)
    assert redact("Lunch at 2 PM?")[1] == 0
