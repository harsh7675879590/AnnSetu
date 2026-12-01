"""Pydantic schemas for users."""

import uuid
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserOut(BaseModel):
    id: uuid.UUID
    name: str
    phone: str
    email: EmailStr | None = None
    role: Literal["customer", "seller", "admin", "ngo"]
    is_active: bool

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
