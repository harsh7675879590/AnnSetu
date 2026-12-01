"""API router for the marketplace (food listings) module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.marketplace.schemas import ListingCreate, ListingOut, ListingUpdate
from app.modules.marketplace.service import MarketplaceService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the marketplace module."""
    return {"module": "marketplace", "status": "ok"}


@router.post("/", response_model=ListingOut)
def create_listing(
    data: ListingCreate,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return MarketplaceService(db).create(uuid.UUID(payload["sub"]), data)


@router.get("/nearby", response_model=list[ListingOut])
def get_nearby_listings(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lng: float = Query(..., ge=-180.0, le=180.0),
    radius_km: float = Query(default=3.0, gt=0.0, le=25.0),
    is_veg: bool | None = None,
    max_price: float | None = Query(default=None, gt=0.0),
    db: Session = Depends(get_db),
) -> Any:
    return MarketplaceService(db).get_nearby(lat, lng, radius_km, is_veg, max_price)


@router.get("/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: uuid.UUID, db: Session = Depends(get_db)) -> Any:
    return MarketplaceService(db).get_by_id(listing_id)


@router.patch("/{listing_id}", response_model=ListingOut)
def update_listing(
    listing_id: uuid.UUID,
    data: ListingUpdate,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return MarketplaceService(db).update(uuid.UUID(payload["sub"]), listing_id, data)


@router.delete("/{listing_id}", response_model=ListingOut)
def cancel_listing(
    listing_id: uuid.UUID,
    payload: dict[str, Any] = Depends(require_roles("seller", "admin")),
    db: Session = Depends(get_db),
) -> Any:
    return MarketplaceService(db).cancel(
        uuid.UUID(payload["sub"]), listing_id, is_admin=payload.get("role") == "admin"
    )
