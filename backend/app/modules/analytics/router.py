"""API router for the analytics module."""

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.analytics.schemas import PlatformKPIs
from app.modules.analytics.service import AnalyticsService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the analytics module."""
    return {"module": "analytics", "status": "ok"}


@router.get("/kpis", response_model=PlatformKPIs)
def get_kpis(
    _payload: dict[str, Any] = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> PlatformKPIs:
    return AnalyticsService(db).get_platform_kpis()
