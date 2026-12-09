from fastapi import APIRouter, Depends, HTTPException

from ... import config, db, security
from ...schemas import LoginIn, RegisterIn

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _public(u: dict) -> dict:
    return {k: u[k] for k in ("id", "name", "email", "role", "is_demo", "created_at") if k in u}


def _session(u: dict) -> dict:
    return {"token": security.create_token(u), "user": _public(u)}


@router.post("/register", dependencies=[Depends(security.auth_limiter)])
def register(body: RegisterIn):
    email = body.email.strip().lower()
    if not security.EMAIL_RE.match(email):
        raise HTTPException(422, "Please enter a valid email address.")
    security.validate_password_strength(body.password)
    if db.one("SELECT id FROM users WHERE email=?", (email,)):
        raise HTTPException(409, "An account with this email already exists.")
    uid = db.execute("INSERT INTO users (name,email,password_hash) VALUES (?,?,?)", (body.name, email, security.hash_password(body.password)))
    return _session(db.one("SELECT * FROM users WHERE id=?", (uid,)))


@router.post("/login", dependencies=[Depends(security.auth_limiter)])
def login(body: LoginIn):
    u = db.one("SELECT * FROM users WHERE email=?", (body.email.strip().lower(),))
    # constant-ish behaviour: always run a bcrypt check to avoid user enumeration by timing
    ok = security.verify_password(body.password, u["password_hash"] if u else security.DUMMY_HASH)
    if not u or not ok:
        raise HTTPException(401, "Incorrect email or password.")
    return _session(u)


@router.post("/demo", dependencies=[Depends(security.auth_limiter)])
def demo_login():
    """One-click evaluation account (disabled when DEMO_MODE=0)."""
    if not config.DEMO_MODE:
        raise HTTPException(403, "Demo mode is disabled on this server.")
    u = db.one("SELECT * FROM users WHERE email=?", (config.DEMO_EMAIL,))
    if not u:
        raise HTTPException(500, "Demo account missing.")
    return _session(u)


@router.get("/me")
def me(user: dict = Depends(security.current_user)):
    return _public(user)
