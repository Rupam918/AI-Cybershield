"""AI CyberShield - FastAPI application entry point.   Run:  uvicorn app.main:app --reload  (from /backend)"""
import logging
import secrets
import subprocess
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import config, db, security
from .api.routes import admin, auth, content, dashboard, scans

from ml import predictor  # noqa: E402  (config adds project root to sys.path)

log = logging.getLogger("cybershield")


def seed_accounts():
    if not config.DEMO_MODE:
        return
    for name, email, pw, role, demo in (("Demo User", config.DEMO_EMAIL, secrets.token_urlsafe(24) + "aA1", "user", 1),
                                        ("Administrator", config.ADMIN_EMAIL, config.ADMIN_PASSWORD, "admin", 0)):
        if not db.one("SELECT id FROM users WHERE email=?", (email,)):
            db.execute("INSERT INTO users (name,email,password_hash,role,is_demo) VALUES (?,?,?,?,?)", (name, email, security.hash_password(pw), role, demo))


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    seed_accounts()
    if not predictor.models_ready():
        log.warning("No trained models found - training demo models on synthetic data (one-off, ~1 min)...")
        subprocess.run([sys.executable, "-m", "ml.train"], cwd=config.ROOT, check=True)
        predictor.reload()
    yield


app = FastAPI(title="AI CyberShield API", version="1.0.0", lifespan=lifespan,
              description="Defensive phishing / scam detection. Static analysis only - URLs are never fetched.")

app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_credentials=False,
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["Authorization", "Content-Type"])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"})
    if request.url.path.startswith("/api") and not request.url.path.startswith("/api/docs"):
        resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    elif not request.url.path.startswith(("/docs", "/redoc", "/openapi")):  # SPA pages
        resp.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'"
    if not request.url.path.startswith("/api"):
        resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    msgs = "; ".join(f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=422, content={"detail": msgs or "Invalid input"})


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    log.exception("Unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


for r in (auth.router, scans.router, dashboard.router, content.router, admin.router):
    app.include_router(r)


@app.get("/api/health")
def health():
    rep = predictor.model_report()
    return {"status": "ok", "models_ready": predictor.models_ready(), "demo_mode_model": rep.get("demo_mode", True)}


# --- Serve the built React app from the same process (single-service deploy) ---
from pathlib import Path as _P  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

_DIST = config.ROOT / "frontend" / "dist"
if _DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "Not found"})
        f = (_DIST / full_path).resolve()
        if full_path and _DIST in f.parents and f.is_file():
            return FileResponse(f)
        return FileResponse(_DIST / "index.html")
