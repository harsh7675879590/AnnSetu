"""Authentication and Redis-backed OTP service."""

import secrets

import redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError, ConflictError
from app.core.security import create_access_token, hash_secret, verify_secret
from app.modules.auth.schemas import TokenResponse, UserRegister, VerifyOTPRequest
from app.modules.users.models import User
from app.modules.users.schemas import UserOut


class AuthService:
    """Handles registration, OTP dispatch, and JWT issuance."""

    OTP_TTL_SECONDS = 300

    def __init__(self, db: Session) -> None:
        self.db = db
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

    def register(self, data: UserRegister) -> TokenResponse:
        existing = self.db.query(User).filter(User.phone == data.phone).first()
        if existing:
            raise ConflictError("Phone number is already registered", "PHONE_EXISTS")

        user = User(name=data.name, phone=data.phone, email=data.email, role=data.role)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        token = create_access_token(str(user.id), user.role)
        return TokenResponse(access_token=token, user=UserOut.model_validate(user))

    def send_otp(self, phone: str) -> dict[str, str]:
        otp = f"{secrets.randbelow(1_000_000):06d}"
        self.redis.setex(f"otp:{phone}", self.OTP_TTL_SECONDS, hash_secret(otp))
        # TODO: Dispatch OTP via Celery SMS gateway in production
        return {"status": "sent", "phone": phone}

    def verify_otp(self, data: VerifyOTPRequest) -> TokenResponse:
        stored_hash = self.redis.get(f"otp:{data.phone}")
        if not stored_hash or not verify_secret(data.otp, stored_hash):
            raise BadRequestError("Invalid or expired OTP", "INVALID_OTP")
        self.redis.delete(f"otp:{data.phone}")

        user = self.db.query(User).filter(User.phone == data.phone).first()
        if not user:
            raise BadRequestError("User not registered for this phone", "USER_NOT_FOUND")
        token = create_access_token(str(user.id), user.role)
        return TokenResponse(access_token=token, user=UserOut.model_validate(user))
