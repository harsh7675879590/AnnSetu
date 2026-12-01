"""Pydantic schemas for EcoSous B2B ingredient exchange."""

from pydantic import BaseModel, Field


class IngredientOffer(BaseModel):
    seller_id: str
    ingredient: str
    quantity: float = Field(gt=0)
    unit: str
    use_by_hours: float = Field(gt=0)
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)
    price_per_unit: float = Field(ge=0)


class ExchangeMatchRequest(BaseModel):
    need: IngredientOffer
    offers: list[IngredientOffer]
    max_distance_km: float = Field(default=5.0, gt=0, le=25.0)
