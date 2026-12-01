"""API router for the auth module."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.auth.schemas import SendOTPRequest, TokenResponse, UserRegister, VerifyOTPRequest
from app.modules.auth.service import AuthService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the auth module."""
    return {"module": "auth", "status": "ok"}


@router.post("/register", response_model=TokenResponse)
def register(data: UserRegister, db: Session = Depends(get_db)) -> TokenResponse:
    return AuthService(db).register(data)


@router.post("/send-otp")
def send_otp(data: SendOTPRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    return AuthService(db).send_otp(data.phone)


@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)) -> TokenResponse:
    return AuthService(db).verify_otp(data)
