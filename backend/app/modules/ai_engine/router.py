"""API router for the AI engine module."""

import uuid
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.ai_engine.schemas import PriceSuggestionRequest, PriceSuggestionResponse
from app.modules.ai_engine.service import DemandInferenceService, DynamicPricingEngine

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the ai_engine module."""
    return {"module": "ai_engine", "status": "ok"}


@router.post("/suggest-price", response_model=PriceSuggestionResponse)
def suggest_price(
    data: PriceSuggestionRequest,
    _payload: dict[str, Any] = Depends(require_roles("seller")),
) -> PriceSuggestionResponse:
    return DynamicPricingEngine().suggest_price(data)


@router.get("/demand-forecast/{seller_id}")
def get_demand_forecast(
    seller_id: uuid.UUID,
    forecast_date: date | None = None,
    _payload: dict[str, Any] = Depends(require_roles("seller", "admin")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target_date = forecast_date or date.today()
    pred = DemandInferenceService(db).get_latest_forecast(str(seller_id), target_date)
    if not pred:
        return {"seller_id": str(seller_id), "forecast_date": str(target_date), "predicted_demand": None}
    return {
        "seller_id": str(seller_id),
        "forecast_date": str(pred.forecast_date),
        "predicted_demand": pred.predicted_demand,
        "predicted_waste": float(pred.predicted_waste) if pred.predicted_waste is not None else None,
        "model_version": pred.model_version,
    }
