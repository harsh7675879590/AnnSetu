"""API router for the sellers module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.sellers.schemas import SellerOnboardRequest, SellerOut, SellerVerifyRequest
from app.modules.sellers.service import SellerService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the sellers module."""
    return {"module": "sellers", "status": "ok"}


@router.post("/onboard", response_model=SellerOut)
def onboard_seller(
    data: SellerOnboardRequest,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return SellerService(db).onboard(uuid.UUID(payload["sub"]), data)


@router.get("/me", response_model=SellerOut)
def get_my_seller_profile(
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return SellerService(db).get_by_user(uuid.UUID(payload["sub"]))


@router.patch("/{seller_id}/verify", response_model=SellerOut)
def verify_seller_fssai(
    seller_id: uuid.UUID,
    data: SellerVerifyRequest,
    payload: dict[str, Any] = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> Any:
    return SellerService(db).verify_fssai(seller_id, uuid.UUID(payload["sub"]), data)
