"""JWT issuance, decoding, and secret hashing helpers."""

import base64
import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.config import settings

try:
    from jose import JWTError, jwt
except ImportError:  # Fallback if python-jose is not installed in local env
    jwt = None

    class JWTError(Exception):
        """Raised when JWT decoding or signature validation fails."""


try:
    from passlib.context import CryptContext

    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except ImportError:
    _pwd_context = None


def hash_secret(raw: str) -> str:
    """Hash a password or OTP using bcrypt (or SHA-256 fallback if passlib missing)."""
    if _pwd_context is not None:
        return _pwd_context.hash(raw)
    salt = settings.SECRET_KEY.encode("utf-8")
    return hmac.new(salt, raw.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_secret(raw: str, hashed: str) -> bool:
    """Verify a raw password or OTP against its stored hash."""
    if _pwd_context is not None:
        return _pwd_context.verify(raw, hashed)
    return hmac.compare_digest(hash_secret(raw), hashed)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(subject: str, role: str, extra_claims: dict[str, Any] | None = None) -> str:
    """Create a signed JWT access token."""
    now = datetime.now(UTC)
    exp = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)

    if jwt is not None:
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    header_b64 = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(settings.SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT token, raising JWTError on failure."""
    if jwt is not None:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(
            settings.SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256
        ).digest()
        if not hmac.compare_digest(_b64url_decode(sig_b64), expected_sig):
            raise JWTError("Invalid token signature")
        payload = json.loads(_b64url_decode(payload_b64))
        if payload.get("exp", 0) < int(datetime.now(UTC).timestamp()):
            raise JWTError("Token has expired")
        return payload
    except ValueError as exc:
        raise JWTError("Malformed token") from exc
