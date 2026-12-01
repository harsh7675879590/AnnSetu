"""API router for the EcoSous B2B exchange module."""

from typing import Any

from fastapi import APIRouter, Depends

from app.core.permissions import require_roles
from app.modules.exchange.schemas import ExchangeMatchRequest
from app.modules.exchange.service import ExchangeMatcher

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the exchange module."""
    return {"module": "exchange", "status": "ok"}


@router.post("/match")
def match_ingredients(
    data: ExchangeMatchRequest,
    _payload: dict[str, Any] = Depends(require_roles("seller")),
) -> list[dict[str, Any]]:
    return ExchangeMatcher().find_matches(data.need, data.offers, data.max_distance_km)
