"""Pydantic schemas for authentication and OTP flows."""

from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.modules.users.schemas import UserOut


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(pattern=r"^\+[1-9]\d{7,14}$")
    email: EmailStr | None = None
    role: Literal["customer", "seller", "ngo"] = "customer"


class SendOTPRequest(BaseModel):
    phone: str = Field(pattern=r"^\+[1-9]\d{7,14}$")


class VerifyOTPRequest(BaseModel):
    phone: str = Field(pattern=r"^\+[1-9]\d{7,14}$")
    otp: str = Field(min_length=6, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
