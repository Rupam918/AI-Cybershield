"""End-to-end API tests (auth, scans, history, reports, privacy, admin, rate limit)."""
import sqlite3
import uuid

from app import config
from app.security import hash_password, reset_rate_limits, verify_password


# ---------------------------------------------------------------- auth
def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_register_login_me_and_hashing(client):
    email = f"a-{uuid.uuid4().hex[:6]}@example.com"
    r = client.post("/api/auth/register", json={"name": "Alice", "email": email, "password": "Secret123"})
    assert r.status_code == 201
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {r.json()['token']}"}).json()
    assert me["email"] == email and "password" not in me and "password_hash" not in me
    assert client.post("/api/auth/login", json={"email": email.upper(), "password": "Secret123"}).status_code == 200
    stored = sqlite3.connect(config.DB_PATH).execute("SELECT password_hash FROM users WHERE email = ?", (email,)).fetchone()[0]
    assert stored.startswith("scrypt$") and "Secret123" not in stored


def test_password_hash_roundtrip():
    h = hash_password("abc12345")
    assert verify_password("abc12345", h) and not verify_password("wrong", h) and h != hash_password("abc12345")


def test_auth_failures(client):
    assert client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "x"}).status_code == 401
    assert client.post("/api/auth/register", json={"name": "A", "email": "bad", "password": "short"}).status_code == 422
    assert client.post("/api/auth/register", json={"name": "Bob", "email": "bob@example.com", "password": "onlyletters"}).status_code == 422
    assert client.post("/api/scan/url", json={"url": "http://x.com"}).status_code == 401
    assert client.get("/api/scans", headers={"Authorization": "Bearer garbage"}).status_code == 401
    ok = {"name": "Dup", "email": f"d-{uuid.uuid4().hex[:6]}@example.com", "password": "Passw0rd1"}
    assert client.post("/api/auth/register", json=ok).status_code == 201
    assert client.post("/api/auth/register", json=ok).status_code == 409


def test_demo_login(client):
    r = client.post("/api/auth/demo")
    assert r.status_code == 200 and r.json()["user"]["email"] == config.DEMO_USER["email"]


# ---------------------------------------------------------------- scans
def test_scan_all_types_and_history(client, auth):
    h, _ = auth
    u = client.post("/api/scan/url", json={"url": "http://paypa1-secure-login.xyz/verify.php"}, headers=h).json()
    e = client.post("/api/scan/email", json={"text": "Subject: Urgent\n\nVerify your password now: http://paypa1-secure-login.xyz/x or your account is closed"}, headers=h).json()
    s = client.post("/api/scan/sms", json={"text": "Congratulations! You won Rs 25,00,000 lottery. Call 9876543210 to claim prize."}, headers=h).json()
    assert u["label"] == "High Risk" and u["input_type"] == "url" and u["id"]
    assert e["risk_score"] >= 70 and s["risk_score"] >= 70
    hist = client.get("/api/scans", headers=h).json()
    assert hist["total"] == 3 and hist["items"][0]["id"] == s["id"]
    assert client.get("/api/scans?input_type=url", headers=h).json()["total"] == 1
    assert client.get("/api/scans?label=Safe", headers=h).json()["total"] == 0
    assert client.get("/api/scans?q=paypa1", headers=h).json()["total"] == 2
    full = client.get(f"/api/scans/{u['id']}", headers=h).json()
    assert full["indicators"] and full["created_at"].endswith("Z")


def test_invalid_inputs_rejected(client, auth):
    h, _ = auth
    for bad in ["javascript:alert(1)", "file:///etc/passwd", "data:text/html;base64,AAAA", "http://bad host.com"]:
        assert client.post("/api/scan/url", json={"url": bad}, headers=h).status_code == 422
    assert client.post("/api/scan/email", json={"text": "short"}, headers=h).status_code == 422
    assert client.post("/api/scan/sms", json={"text": "x" * 2001}, headers=h).status_code == 422
    assert client.get("/api/scans?limit=1000", headers=h).status_code == 422
    assert client.get("/api/scans?input_type=evil", headers=h).status_code == 422


def test_ssrf_style_urls_are_only_analysed(client, auth):
    h, _ = auth
    r = client.post("/api/scan/url", json={"url": "http://169.254.169.254/latest/meta-data/"}, headers=h)
    assert r.status_code == 200 and r.json()["risk_score"] >= 35
    assert any("never" in n.lower() for n in r.json()["notes"])


def test_sensitive_values_are_masked_before_storage(client, auth):
    h, _ = auth
    r = client.post("/api/scan/sms", json={"text": "Your OTP is 482913 and my password: Hunter2024! card 4111 1111 1111 1111"}, headers=h).json()
    assert r["redactions"] >= 3
    raw = sqlite3.connect(config.DB_PATH).execute("SELECT input_preview || result_json FROM scans WHERE id = ?", (r["id"],)).fetchone()[0]
    for secret in ("482913", "Hunter2024", "4111 1111"):
        assert secret not in raw
    assert client.get(f"/api/scans/{r['id']}/report.pdf", headers=h).status_code == 200


def test_pdf_report(client, auth):
    h, _ = auth
    s = client.post("/api/scan/email", json={"text": "Subject: Action required\n\nDear customer verify your account at http://paypa1-secure-login.xyz/verify.php immediately"}, headers=h).json()
    r = client.get(f"/api/scans/{s['id']}/report.pdf", headers=h)
    assert r.status_code == 200 and r.content.startswith(b"%PDF") and r.headers["content-type"] == "application/pdf"
    assert len(r.content) > 2500


def test_isolation_between_users(client, auth):
    h1, _ = auth
    scan = client.post("/api/scan/url", json={"url": "https://github.com"}, headers=h1).json()
    import uuid as _u
    tok = client.post("/api/auth/register", json={"name": "Eve", "email": f"e-{_u.uuid4().hex[:6]}@example.com", "password": "Passw0rd1"}).json()["token"]
    h2 = {"Authorization": f"Bearer {tok}"}
    assert client.get(f"/api/scans/{scan['id']}", headers=h2).status_code == 404
    assert client.get(f"/api/scans/{scan['id']}/report.pdf", headers=h2).status_code == 404
    assert client.delete(f"/api/scans/{scan['id']}", headers=h2).status_code == 404
    assert client.get("/api/scans", headers=h2).json()["total"] == 0


def test_sql_injection_in_search_is_inert(client, auth):
    h, _ = auth
    client.post("/api/scan/url", json={"url": "https://github.com"}, headers=h)
    r = client.get("/api/scans", params={"q": "' OR 1=1 --"}, headers=h)
    assert r.status_code == 200 and r.json()["total"] == 0
    assert client.get("/api/scans", params={"q": "%"}, headers=h).json()["total"] == 0   # LIKE wildcards are escaped


def test_delete_and_clear_history(client, auth):
    h, _ = auth
    ids = [client.post("/api/scan/url", json={"url": f"https://example{i}.com"}, headers=h).json()["id"] for i in range(3)]
    assert client.delete(f"/api/scans/{ids[0]}", headers=h).status_code == 204
    assert client.get("/api/scans", headers=h).json()["total"] == 2
    assert client.delete("/api/scans", headers=h).json()["deleted"] == 2
    assert client.get("/api/scans", headers=h).json()["total"] == 0


# ---------------------------------------------------------------- dashboard / reports / feedback / admin
def test_dashboard_and_reports(client, auth):
    h, _ = auth
    empty = client.get("/api/dashboard", headers=h).json()
    assert empty["totals"]["total"] == 0 and len(empty["daily"]) == 14
    client.post("/api/scan/url", json={"url": "https://github.com"}, headers=h)
    client.post("/api/scan/url", json={"url": "http://paypa1-secure-login.xyz/verify.php"}, headers=h)
    client.post("/api/scan/sms", json={"text": "Dear customer, your SBI account is blocked. Share the OTP to reactivate. Call 9876543210"}, headers=h)
    d = client.get("/api/dashboard", headers=h).json()
    assert d["totals"]["total"] == 3 and d["totals"]["safe"] == 1 and d["totals"]["high_risk"] == 2
    assert d["type_totals"] == {"url": 2, "email": 0, "sms": 1} and len(d["recent"]) == 3 and d["daily"][-1]["total"] == 3
    rep = client.get("/api/reports/summary", headers=h).json()
    assert rep["total"] == 3 and sum(b["count"] for b in rep["risk_histogram"]) == 3 and rep["highest_risk"][0]["risk_score"] >= 70


def test_feedback_flow(client, auth):
    h, _ = auth
    s = client.post("/api/scan/url", json={"url": "https://github.com"}, headers=h).json()
    assert client.post("/api/feedback", json={"scan_id": s["id"], "verdict": "correct", "comment": "good"}, headers=h).status_code == 201
    assert client.post("/api/feedback", json={"scan_id": 999999, "verdict": "correct"}, headers=h).status_code == 404
    assert client.post("/api/feedback", json={"verdict": "general", "comment": ""}, headers=h).status_code == 422
    assert client.post("/api/feedback", json={"verdict": "bogus"}, headers=h).status_code == 422
    assert client.post("/api/feedback", json={"verdict": "correct"}).status_code == 401


def test_admin_access_control(client, auth, admin_headers):
    h, _ = auth
    assert client.get("/api/admin/overview", headers=h).status_code == 403
    assert client.get("/api/admin/overview").status_code == 401
    o = client.get("/api/admin/overview", headers=admin_headers).json()
    assert o["users"] >= 2 and o["scans"] >= 1 and "model_card" in o
    assert all("password" not in u for u in o["recent_users"])


def test_meta_endpoints(client):
    info = client.get("/api/model-info").json()
    assert info["models"]["url"]["demo_mode"] is True and info["limitations"]
    assert set(client.get("/api/samples").json()) == {"url", "email", "sms"}


def test_demo_seed_populates_dashboard(client):
    tok = client.post("/api/auth/demo").json()["token"]
    d = client.get("/api/dashboard", headers={"Authorization": f"Bearer {tok}"}).json()
    assert d["totals"]["total"] >= 20 and d["totals"]["high_risk"] > 0


def test_security_headers_and_rate_limit(client, auth):
    r = client.get("/api/health")
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["x-frame-options"] == "DENY"
    h, _ = auth
    reset_rate_limits(); config.RATE_LIMIT_ENABLED = True
    try:
        codes = [client.post("/api/auth/login", json={"email": "x@example.com", "password": "bad"}).status_code for _ in range(15)]
        assert 429 in codes
    finally:
        config.RATE_LIMIT_ENABLED = False; reset_rate_limits()
