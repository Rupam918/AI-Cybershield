"""Password hashing (bcrypt), JWT tokens, rate limiting, auth dependencies."""
import re
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import config, db

_bearer = HTTPBearer(auto_error=False)
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode()


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode("utf-8"), hashed.encode())
    except ValueError:
        return False


DUMMY_HASH = bcrypt.hashpw(b"timing-equaliser", bcrypt.gensalt(rounds=12)).decode()


def validate_password_strength(pw: str):
    if len(pw.encode("utf-8")) > 72:
        raise HTTPException(422, "Password must be at most 72 bytes.")
    if len(pw) < 8 or not re.search(r"[a-z]", pw) or not re.search(r"[A-Z]", pw) or not re.search(r"\d", pw):
        raise HTTPException(422, "Password needs 8+ characters with upper-case, lower-case and a digit.")


def create_token(user: dict) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=config.JWT_EXPIRE_HOURS)
    return jwt.encode({"sub": str(user["id"]), "role": user["role"], "exp": exp}, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def current_user(creds: HTTPAuthorizationCredentials = Depends(_bearer)) -> dict:
    if not creds:
        raise HTTPException(401, "Authentication required.")
    try:
        data = jwt.decode(creds.credentials, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
        user = db.one("SELECT id,name,email,role,is_demo,created_at FROM users WHERE id=?", (int(data["sub"]),))
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(401, "Invalid or expired token.")
    if not user:
        raise HTTPException(401, "User no longer exists.")
    return user


def admin_user(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(403, "Administrator access required.")
    return user


class RateLimiter:
    """Tiny in-memory sliding-window limiter (per client IP + bucket). Use Redis in production."""

    def __init__(self, limit: int, window: int, bucket: str):
        self.limit, self.window, self.bucket = limit, window, bucket
        self.hits: dict[str, deque] = defaultdict(deque)
        self.lock = threading.Lock()

    def __call__(self, request: Request):
        key = f"{self.bucket}:{request.client.host if request.client else 'unknown'}"
        now = time.time()
        with self.lock:
            q = self.hits[key]
            while q and q[0] < now - self.window:
                q.popleft()
            if len(q) >= self.limit:
                raise HTTPException(429, "Too many requests. Please slow down.")
            q.append(now)


auth_limiter = RateLimiter(20, 60, "auth")
scan_limiter = RateLimiter(60, 60, "scan")
