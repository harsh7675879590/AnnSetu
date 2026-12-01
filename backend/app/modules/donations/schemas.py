"""Pydantic schemas for NGO donations and sponsored meal credits."""

import uuid

from pydantic import BaseModel, Field


class DonationCreate(BaseModel):
    partner_id: uuid.UUID
    listing_id: uuid.UUID | None = None
    quantity: int = Field(gt=0)


class DonationOut(BaseModel):
    id: uuid.UUID
    seller_id: uuid.UUID
    partner_id: uuid.UUID
    quantity: int
    safety_status: str

    model_config = {"from_attributes": True}
