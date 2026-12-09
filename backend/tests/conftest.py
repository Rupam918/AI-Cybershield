import os
import sys
import tempfile
from pathlib import Path

# Isolated database + secrets for the test run (must be set BEFORE importing the app).
_TMP = tempfile.mkdtemp(prefix="cybershield-test-")
os.environ["CYBERSHIELD_DATA_DIR"] = _TMP
os.environ["CYBERSHIELD_DEMO_MODE"] = "1"
os.environ["CYBERSHIELD_RATE_LIMIT"] = "0"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _register(client, email, name="Test User", password="Passw0rd!x"):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert r.status_code == 201, r.text
    return r.json()


@pytest.fixture()
def auth(client):
    """A fresh user with auth headers."""
    import uuid
    data = _register(client, f"user-{uuid.uuid4().hex[:8]}@example.com")
    return {"Authorization": f"Bearer {data['token']}"}, data["user"]


@pytest.fixture()
def admin_headers(client):
    r = client.post("/api/auth/login", json={"email": "admin@cybershield.demo", "password": "Admin@12345"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}
