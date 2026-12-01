"""Pydantic schemas for ingredient inventory and batch tracking."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class IngredientCreate(BaseModel):
    ingredient_name: str = Field(min_length=2, max_length=200)
    quantity: float = Field(gt=0)
    unit: str = Field(min_length=1, max_length=20)


class BatchCreate(BaseModel):
    ingredient_id: uuid.UUID
    received_at: datetime
    use_by: datetime
    storage_conditions: str | None = None
    quantity: float = Field(gt=0)


class IngredientOut(BaseModel):
    id: uuid.UUID
    seller_id: uuid.UUID
    ingredient_name: str
    quantity: float
    unit: str

    model_config = {"from_attributes": True}
