"""Pydantic schemas for orders and pickup confirmation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    listing_id: uuid.UUID
    quantity: int = Field(gt=0)


class PickupConfirmRequest(BaseModel):
    otp: str = Field(min_length=6, max_length=6)


class OrderOut(BaseModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    listing_id: uuid.UUID
    quantity: int
    total_amount: float
    status: str
    pickup_code: str | None = None
    picked_up_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
