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


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://agent-6b1a393adba98b8ae70c3--ai-cybershield-oi49.netlify.app",
        "https://ai-cybershield-oi49.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"})
    if not request.url.path.startswith(("/docs", "/redoc", "/openapi")):  # Swagger UI needs inline scripts
        resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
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



app = FastAPI()

@app.get("/")
async def home():
    return {"message": "AI CyberShield API is running"}

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "message": "Backend is running"
    }