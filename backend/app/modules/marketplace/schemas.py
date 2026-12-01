"""Pydantic schemas for surplus food listings."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class ListingCreate(BaseModel):
    food_name: str = Field(min_length=2, max_length=200)
    description: str | None = None
    quantity: int = Field(gt=0)
    original_price: float = Field(gt=0)
    discounted_price: float = Field(gt=0)
    pickup_deadline: datetime
    is_veg: bool = True
    allergen_info: str | None = None
    image_url: str | None = None

    @model_validator(mode="after")
    def validate_discount(self) -> "ListingCreate":
        if self.discounted_price >= self.original_price:
            raise ValueError("discounted_price must be strictly less than original_price")
        return self


class ListingUpdate(BaseModel):
    quantity_remaining: int | None = Field(default=None, ge=0)
    discounted_price: float | None = Field(default=None, gt=0)


class ListingOut(BaseModel):
    id: uuid.UUID
    seller_id: uuid.UUID
    food_name: str
    description: str | None = None
    quantity: int
    quantity_remaining: int
    original_price: float
    discounted_price: float
    pickup_deadline: datetime
    is_veg: bool
    allergen_info: str | None = None
    image_url: str | None = None
    status: str

    model_config = {"from_attributes": True}
