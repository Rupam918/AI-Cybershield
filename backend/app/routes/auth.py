import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status

from app import config
from app.database import get_db
from app.schemas import LoginIn, RegisterIn
from app.security import create_token, get_current_user, hash_password, rate_limit, verify_password
from app.services.scan_service import now_iso

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Constant-time-ish defence against user enumeration: always run one scrypt verify.
_DUMMY_HASH = hash_password("dummy-password-1")


def _public(u: sqlite3.Row) -> dict:
    return {"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"], "created_at": u["created_at"]}


@router.post("/register", status_code=201, dependencies=[Depends(rate_limit("register", 8))])
def register(body: RegisterIn, db: sqlite3.Connection = Depends(get_db)):
    if db.execute("SELECT 1 FROM users WHERE email = ?", (body.email,)).fetchone():
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    cur = db.execute("INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?,?,?,?,?)",
                     (body.name, body.email, hash_password(body.password), "user", now_iso()))
    db.commit()
    user = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"token": create_token(user), "user": _public(user)}


@router.post("/login", dependencies=[Depends(rate_limit("login", 12))])
def login(body: LoginIn, db: sqlite3.Connection = Depends(get_db)):
    user = db.execute("SELECT * FROM users WHERE email = ?", (body.email.strip().lower(),)).fetchone()
    ok = verify_password(body.password, user["password_hash"] if user else _DUMMY_HASH)
    if not user or not ok:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return {"token": create_token(user), "user": _public(user)}


@router.post("/demo", dependencies=[Depends(rate_limit("demo", 20))])
def demo_login(db: sqlite3.Connection = Depends(get_db)):
    """One-click evaluator login. Only available when CYBERSHIELD_DEMO_MODE=1."""
    if not config.DEMO_MODE:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Demo mode is disabled")
    user = db.execute("SELECT * FROM users WHERE email = ?", (config.DEMO_USER["email"],)).fetchone()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Demo account not seeded")
    return {"token": create_token(user), "user": _public(user)}


@router.get("/me")
def me(user: sqlite3.Row = Depends(get_current_user)):
    return _public(user)
