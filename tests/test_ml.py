"""Model, feature-extraction and sanitiser tests."""
import json
from pathlib import Path

import pytest

from ml import analyzer, predictor
from ml.url_features import defang, extract_features, registered_domain, url_notes
from ml.text_features import extract_urls, preprocess_text

CASES = json.loads((Path(__file__).resolve().parents[1] / "sample_data" / "test_cases.json").read_text(encoding="utf-8"))


def test_url_features_ip_and_at():
    f = extract_features("http://192.168.1.5:8080/login")
    assert f["is_ip"] == 1 and f["is_https"] == 0 and f["nonstandard_port"] == 1
    assert extract_features("http://google.com@evil.tk/")["has_at"] == 1


def test_brand_impersonation_features():
    assert extract_features("https://paypa1-secure.com/login")["leet_substitution"] == 1
    assert extract_features("https://paypal.com.evil.xyz/")["brand_in_subdomain"] == 1
    assert extract_features("https://www.paypal.com/signin")["brand_in_domain_mismatch"] == 0   # official domain


def test_registered_domain():
    assert registered_domain("a.b.example.co.in")[0] == "example.co.in"
    assert registered_domain("login.example.com")[0] == "example.com"


def test_defang_and_notes():
    assert defang("http://evil.com/x").startswith("hxxp://evil[.]com")
    assert any("user-info" in n["label"] for n in url_notes("http://google.com@evil.com"))
    assert any("Private" in n["label"] for n in url_notes("http://127.0.0.1/admin"))   # flagged, never fetched


def test_text_preprocessing_and_link_extraction():
    assert "urltoken" in preprocess_text("visit http://x.top/a now")
    assert extract_urls("mail me at a@b.com or see bit.ly/abc123.")[0][0] == "bit.ly/abc123"


@pytest.mark.parametrize("kind", ["url", "email", "sms"])
def test_independent_cases_accuracy(kind):
    rows = CASES[kind]
    ok = sum((predictor.predict_proba(kind, r["text"]) >= 0.5) == (r["expected"] == "malicious") for r in rows)
    assert ok / len(rows) >= 0.8, f"{kind}: only {ok}/{len(rows)} correct"


def test_report_structure_and_separate_confidence():
    r = analyzer.analyze_url("http://paypal-account-verify.top/signin.php?session=1")
    assert r["verdict"] in ("Suspicious", "High Risk")
    assert 0 <= r["risk_score"] <= 100 and 0 <= r["confidence"] <= 100
    assert r["indicators"] and r["model"]["demo_mode"] is True


def test_sms_otp_request_flagged_but_legit_otp_not():
    bad = analyzer.analyze_text("sms", "Bank security team: please share the OTP you just received to stop fraud, urgent")
    good = analyzer.analyze_text("sms", "482913 is your OTP for login. Valid for 10 minutes. Do not share this code with anyone.")
    assert any(f["category"] == "otp_request" for f in bad["rule_flags"])
    assert not any(f["category"] == "otp_request" for f in good["rule_flags"])
    assert bad["risk_score"] > good["risk_score"]


def test_email_highlights_point_inside_text():
    text = CASES["email"][5]["text"]
    r = analyzer.analyze_text("email", text)
    assert r["highlights"]
    for h in r["highlights"]:
        assert text[h["start"]:h["end"]] == h["text"]
