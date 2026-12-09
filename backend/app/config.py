"""Central configuration (override via environment variables)."""
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # project root
if str(ROOT) not in sys.path:                       # make the `ml` package importable
    sys.path.insert(0, str(ROOT))

DATA_DIR = Path(os.getenv("CYBERSHIELD_DATA_DIR", ROOT / "backend" / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.getenv("CYBERSHIELD_DB", DATA_DIR / "cybershield.db"))
SCHEMA_PATH = ROOT / "database" / "schema.sql"
CONTENT_DIR = Path(__file__).resolve().parent / "content"
SAMPLE_CASES = ROOT / "sample_data" / "test_cases.json"

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "8"))


def _secret() -> str:
    env = os.getenv("JWT_SECRET")
    if env:
        return env
    f = DATA_DIR / ".jwt_secret"          # generated once, kept outside version control
    if not f.exists():
        f.write_text(secrets.token_urlsafe(48))
        try:
            f.chmod(0o600)
        except OSError:
            pass
    return f.read_text().strip()


JWT_SECRET = _secret()

# Demo / admin accounts (seeded at start-up when DEMO_MODE=1). CHANGE THESE FOR ANY REAL DEPLOYMENT.
DEMO_MODE = os.getenv("DEMO_MODE", "1") == "1"
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@cybershield.local")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@12345")
DEMO_EMAIL = "demo@cybershield.local"

CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]

MAX_URL_LEN = 2048
MAX_TEXT_LEN = 10_000
