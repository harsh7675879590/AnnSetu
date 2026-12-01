"""API router for the donations and meal credits module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.donations.schemas import DonationCreate, DonationOut
from app.modules.donations.service import DonationService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the donations module."""
    return {"module": "donations", "status": "ok"}


@router.post("/", response_model=DonationOut)
def create_donation(
    data: DonationCreate,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return DonationService(db).create_donation(uuid.UUID(payload["sub"]), data)
