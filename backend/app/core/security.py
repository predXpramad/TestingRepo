
# * Password hashing (bcrypt/passlib) & JWT encode/decode

import threading
import time
import uuid

from pwdlib import PasswordHash
from app.core.config import settings
import secrets
from jwt import encode as jwt_encode, decode as jwt_decode
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel
from datetime import datetime, UTC, timedelta
from app.schemas.auth import UserResponse

class Token(BaseModel):
    access_token: str
    token_type: str

_REVOKED_LOCK = threading.Lock()
_REVOKED_JTIS: dict[str, float] = {}



# Secret key
def generate_secret_key():
    print(secrets.token_urlsafe(32))

# Hash Password
password_hash = PasswordHash.recommended()

def hash_password(password):
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


# JWT Token Lifecycle Management
def _prune_revoked_tokens(now_ts: float) -> None:
    expired = [jti for jti, exp_ts in _REVOKED_JTIS.items() if exp_ts <= now_ts]
    for jti in expired:
        _REVOKED_JTIS.pop(jti, None)

def revoke_tokens(token: str) -> None:
    try:
        payload = jwt_decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "sub"]}
        )
    except InvalidTokenError:
        return
    jti = payload.get("jti")
    exp = payload.get("exp")
    if isinstance(jti, str) and jti and isinstance(exp, (int, float)):
        now_ts = time.time()
        with _REVOKED_LOCK:
            _prune_revoked_tokens(now_ts)
            if exp > now_ts:
                _REVOKED_JTIS[jti] = float(exp)


def is_token_revoked(jti: str):
    now_ts = time.time()
    with _REVOKED_LOCK:
        _prune_revoked_tokens(now_ts)
        return jti in _REVOKED_JTIS

# JWT Access Token
def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(UTC) + (expires_delta or timedelta(minutes=settings.jwt_token_expire_minutes))
    payload: dict = {
        "sub": subject,
        "exp": expire,
        "jti": str(uuid.uuid4())
    }
    return jwt_encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    payload = jwt_decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm]
    )
    jti = payload.get("jti")
    sub = payload.get("sub")
    if isinstance(jti, str) and jti and is_token_revoked(jti):
        raise InvalidTokenError("Token is Revoked")
    if not isinstance(sub, str) or not sub:
        
        raise InvalidTokenError("Subject context is missing")
    return sub
