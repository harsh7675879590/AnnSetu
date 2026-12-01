"""Pydantic schemas for seller onboarding and FSSAI verification."""

import uuid

from pydantic import BaseModel, Field


class SellerOnboardRequest(BaseModel):
    business_name: str = Field(min_length=2, max_length=200)
    fssai_number: str = Field(min_length=14, max_length=50)
    address: str = Field(min_length=5)
    city: str = Field(min_length=2, max_length=100)
    pincode: str = Field(min_length=5, max_length=10)
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)


class SellerVerifyRequest(BaseModel):
    fssai_verified: bool
    notes: str | None = None


class SellerOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    business_name: str
    fssai_number: str
    fssai_verified: bool
    address: str
    city: str | None = None
    pincode: str | None = None
    is_active: bool

    model_config = {"from_attributes": True}
