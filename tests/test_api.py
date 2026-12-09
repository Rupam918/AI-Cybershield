"""End-to-end API tests (auth, validation, scans, history, PDF, dashboard, admin, feedback)."""
from app import config


def test_health(client):
    j = client.get("/api/health").json()
    assert j["models_ready"] and j["demo_mode_model"]


def test_auth_required(client):
    assert client.post("/api/scan/url", json={"url": "http://x.com"}).status_code == 401
    assert client.get("/api/scans").status_code == 401


def test_register_validation_and_login(client):
    assert client.post("/api/auth/register", json={"name": "A B", "email": "bad", "password": "Str0ngPass1"}).status_code == 422
    assert client.post("/api/auth/register", json={"name": "Weak", "email": "w@example.com", "password": "weakpass"}).status_code == 422
    assert client.post("/api/auth/register", json={"name": "<b>x</b>", "email": "w2@example.com", "password": "Str0ngPass1"}).status_code == 422
    r = client.post("/api/auth/register", json={"name": "Lena", "email": "lena@example.com", "password": "Str0ngPass1"})
    assert r.status_code == 200
    assert client.post("/api/auth/register", json={"name": "Lena", "email": "LENA@example.com", "password": "Str0ngPass1"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "lena@example.com", "password": "wrong"}).status_code == 401
    ok = client.post("/api/auth/login", json={"email": "lena@example.com", "password": "Str0ngPass1"})
    assert ok.status_code == 200 and "token" in ok.json()


def test_password_is_hashed_in_db():
    from app import db
    row = db.one("SELECT password_hash FROM users WHERE email='lena@example.com'")
    assert row["password_hash"].startswith("$2") and "Str0ngPass1" not in row["password_hash"]


def test_url_scan_flow(client, auth):
    r = client.post("/api/scan/url", json={"url": "http://paypal-account-verify.top/signin.php"}, headers=auth)
    assert r.status_code == 200
    j = r.json()
    assert j["report"]["verdict"] in ("Suspicious", "High Risk") and j["report"]["defanged"].startswith("hxxp")
    safe = client.post("/api/scan/url", json={"url": "https://www.wikipedia.org"}, headers=auth).json()
    assert safe["report"]["verdict"] == "Safe"


def test_url_input_validation_blocks_dangerous_schemes(client, auth):
    for bad in ["javascript:alert(1)", "file:///etc/passwd", "data:text/html,<script>", "http://exa mple.com", "ftp2://x.com", "http://", "localhost"]:
        assert client.post("/api/scan/url", json={"url": bad}, headers=auth).status_code == 422, bad
    assert client.post("/api/scan/url", json={"url": "a" * 5000}, headers=auth).status_code == 422


def test_ssrf_targets_are_analysed_not_fetched(client, auth):
    r = client.post("/api/scan/url", json={"url": "http://169.254.169.254/latest/meta-data/"}, headers=auth)
    assert r.status_code == 200
    assert any("Private" in f["label"] for f in r.json()["report"]["rule_flags"])


def test_sensitive_data_is_redacted_before_storage(client, auth):
    r = client.post("/api/scan/sms", json={"text": "Your OTP is 998877. Card 4111 1111 1111 1111 password: hunter2secret"}, headers=auth)
    assert r.status_code == 200
    j = r.json()
    for secret in ("998877", "4111 1111 1111 1111", "hunter2secret"):
        assert secret not in j["input_preview"]
    assert j["report"]["redactions"] >= 3


def test_email_and_sms_scan(client, auth):
    e = client.post("/api/scan/email", json={"text": "Subject: URGENT\n\nDear Customer, verify your account within 24 hours at http://bank-verify.top/login or it will be blocked."}, headers=auth).json()
    assert e["report"]["verdict"] == "High Risk" and e["report"]["highlights"] and e["report"]["links"]
    s = client.post("/api/scan/sms", json={"text": "See you at lunch tomorrow?"}, headers=auth).json()
    assert s["report"]["verdict"] == "Safe"


def test_history_filter_detail_pdf_delete(client, auth):
    h = client.get("/api/scans", headers=auth).json()
    assert h["total"] >= 4
    only = client.get("/api/scans?type=sms", headers=auth).json()
    assert only["items"] and all(i["input_type"] == "sms" for i in only["items"])
    sid = h["items"][0]["id"]
    assert client.get(f"/api/scans/{sid}", headers=auth).json()["report"]["indicators"] is not None
    pdf = client.get(f"/api/scans/{sid}/pdf", headers=auth)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert client.get("/api/scans?q=%25%27%3B--", headers=auth).status_code == 200     # injection-ish search is harmless


def test_scans_are_private_per_user(client, auth):
    other = client.post("/api/auth/register", json={"name": "Other", "email": "other@example.com", "password": "Str0ngPass1"}).json()["token"]
    H2 = {"Authorization": "Bearer " + other}
    sid = client.get("/api/scans", headers=auth).json()["items"][0]["id"]
    assert client.get(f"/api/scans/{sid}", headers=H2).status_code == 404
    assert client.get(f"/api/scans/{sid}/pdf", headers=H2).status_code == 404


def test_dashboard_and_reports(client, auth):
    d = client.get("/api/dashboard/stats", headers=auth).json()
    assert d["total_scans"] >= 4 and sum(d["by_verdict"].values()) == d["total_scans"]
    assert len(d["timeline"]["labels"]) == 14
    t = client.get("/api/reports/threats", headers=auth).json()
    assert sum(t["risk_histogram"]["counts"]) == t["scans_analysed"]


def test_feedback_and_content(client, auth):
    sid = client.get("/api/scans", headers=auth).json()["items"][0]["id"]
    assert client.post("/api/feedback", json={"scan_id": sid, "rating": 5, "was_correct": True, "comment": "nice"}, headers=auth).status_code == 200
    assert client.post("/api/feedback", json={"scan_id": 99999, "rating": 5}, headers=auth).status_code == 404
    assert client.post("/api/feedback", json={"rating": 9}, headers=auth).status_code == 422
    assert len(client.get("/api/awareness").json()["topics"]) == 7
    assert client.get("/api/model/info").json()["demo_mode"] is True
    assert set(client.get("/api/samples").json()) >= {"url", "email", "sms"}


def test_admin_protected_and_works(client, auth):
    assert client.get("/api/admin/overview", headers=auth).status_code == 403
    tok = client.post("/api/auth/login", json={"email": config.ADMIN_EMAIL, "password": config.ADMIN_PASSWORD}).json()["token"]
    A = {"Authorization": "Bearer " + tok}
    o = client.get("/api/admin/overview", headers=A).json()
    assert o["users"] >= 3 and o["feedback_count"] >= 1
    assert client.get("/api/admin/users", headers=A).status_code == 200
    assert client.get("/api/admin/feedback", headers=A).status_code == 200


def test_demo_login(client):
    assert client.post("/api/auth/demo").status_code == 200


def test_clear_history(client, auth):
    n = client.delete("/api/scans", headers=auth).json()["deleted"]
    assert n >= 4 and client.get("/api/scans", headers=auth).json()["total"] == 0


def test_security_headers(client):
    r = client.get("/api/health")
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["x-frame-options"] == "DENY"
