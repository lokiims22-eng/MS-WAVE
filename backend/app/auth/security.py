import hashlib, hmac, secrets, time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from threading import Lock
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHash
from fastapi import Depends, HTTPException, Request, Response
from app.config import settings

_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2, hash_len=32, salt_len=16)


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bool(password_hash) and _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHash):
        return False


class SessionStore:
    def __init__(self):
        self._data: dict[str, tuple[str, float]] = {}
        self._lock = Lock()

    def create(self, username: str) -> str:
        sid = secrets.token_urlsafe(48)
        expires = time.time() + settings.session_max_age_seconds
        with self._lock:
            self._data[sid] = (username, expires)
        return sid

    def get(self, sid: str | None) -> str | None:
        if not sid:
            return None
        with self._lock:
            item = self._data.get(sid)
            if not item:
                return None
            username, expires = item
            if expires <= time.time():
                self._data.pop(sid, None)
                return None
            return username

    def delete(self, sid: str | None):
        if sid:
            with self._lock:
                self._data.pop(sid, None)

    def cleanup(self):
        now = time.time()
        with self._lock:
            for sid, (_, exp) in list(self._data.items()):
                if exp <= now:
                    self._data.pop(sid, None)

    def count(self) -> int:
        with self._lock:
            return len(self._data)


sessions = SessionStore()

class LoginLimiter:
    def __init__(self):
        self._attempts = defaultdict(list)
        self._lock = Lock()

    def _key(self, value: str) -> str:
        return hashlib.sha256(value.encode()).hexdigest()

    def allowed(self, value: str) -> bool:
        now = time.monotonic()
        cutoff = now - settings.login_rate_limit_window_seconds
        key = self._key(value)
        with self._lock:
            self._attempts[key] = [x for x in self._attempts[key] if x >= cutoff]
            return len(self._attempts[key]) < settings.login_rate_limit_attempts

    def fail(self, value: str):
        with self._lock:
            self._attempts[self._key(value)].append(time.monotonic())

    def reset(self, value: str):
        with self._lock:
            self._attempts.pop(self._key(value), None)

limiter = LoginLimiter()


def authenticate(username: str, password: str) -> bool:
    return hmac.compare_digest(username, settings.ms_wave_user) and verify_password(password, settings.ms_wave_password_hash)


def set_session_cookie(response: Response, sid: str):
    response.set_cookie(settings.session_cookie_name, sid, max_age=settings.session_max_age_seconds,
                        httponly=True, secure=settings.cookie_secure,
                        samesite=settings.cookie_samesite, path='/')


def clear_session_cookie(response: Response):
    response.delete_cookie(settings.session_cookie_name, path='/')


def current_user(request: Request) -> str:
    username = sessions.get(request.cookies.get(settings.session_cookie_name))
    if not username:
        raise HTTPException(status_code=401, detail='Authentication required.')
    return username

require_user = current_user
