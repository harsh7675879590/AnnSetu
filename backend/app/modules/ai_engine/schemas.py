"""Pydantic schemas for AI dynamic pricing and demand forecasting."""

from pydantic import BaseModel, Field


class PriceSuggestionRequest(BaseModel):
    original_price: float = Field(gt=0)
    quantity_remaining: int = Field(gt=0)
    original_quantity: int = Field(gt=0)
    minutes_to_deadline: int = Field(ge=0)
    predicted_demand: int = Field(ge=0)


class PriceSuggestionResponse(BaseModel):
    suggested_price: float
    discount_percent: float
    urgency_level: str
