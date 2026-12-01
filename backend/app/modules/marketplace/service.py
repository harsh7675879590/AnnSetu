"""Marketplace listing creation, geospatial discovery, and lifecycle service."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.database.audit import record_audit
from app.modules.marketplace.models import FoodListing
from app.modules.marketplace.schemas import ListingCreate, ListingUpdate
from app.modules.sellers.models import Seller

try:
    from geoalchemy2 import Geography
    from geoalchemy2.functions import ST_DWithin
except ImportError:
    Geography = None
    ST_DWithin = None


class MarketplaceService:
    """Manages food listings and PostGIS nearby discovery."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, user_id: uuid.UUID, data: ListingCreate) -> FoodListing:
        seller = self.db.query(Seller).filter(Seller.user_id == user_id).first()
        if not seller:
            raise NotFoundError("Seller")
        if not seller.fssai_verified:
            raise ForbiddenError("FSSAI verification is required before publishing listings", "FSSAI_UNVERIFIED")

        listing = FoodListing(
            seller_id=seller.id,
            food_name=data.food_name,
            description=data.description,
            quantity=data.quantity,
            quantity_remaining=data.quantity,
            original_price=data.original_price,
            discounted_price=data.discounted_price,
            pickup_deadline=data.pickup_deadline,
            is_veg=data.is_veg,
            allergen_info=data.allergen_info,
            image_url=data.image_url,
        )
        self.db.add(listing)
        self.db.flush()
        record_audit(self.db, "food_listing", listing.id, "create", actor_id=user_id)
        self.db.commit()
        self.db.refresh(listing)
        return listing

    def get_nearby(
        self,
        lat: float,
        lng: float,
        radius_km: float = 3.0,
        is_veg: bool | None = None,
        max_price: float | None = None,
    ) -> list[FoodListing]:
        now = datetime.now(UTC)
        query = (
            self.db.query(FoodListing)
            .join(Seller, FoodListing.seller_id == Seller.id)
            .filter(
                Seller.fssai_verified.is_(True),
                FoodListing.status == "active",
                FoodListing.pickup_deadline > now,
                FoodListing.quantity_remaining > 0,
            )
        )
        if ST_DWithin is not None and Geography is not None:
            point = f"POINT({lng} {lat})"
            query = query.filter(
                ST_DWithin(
                    Seller.location.cast(Geography),
                    func.ST_GeogFromText(point),
                    radius_km * 1000.0,
                )
            )
        if is_veg is not None:
            query = query.filter(FoodListing.is_veg == is_veg)
        if max_price is not None:
            query = query.filter(FoodListing.discounted_price <= max_price)

        return query.order_by(FoodListing.pickup_deadline.asc()).all()

    def get_by_id(self, listing_id: uuid.UUID) -> FoodListing:
        listing = self.db.query(FoodListing).filter(FoodListing.id == listing_id).first()
        if not listing:
            raise NotFoundError("FoodListing")
        return listing

    def update(self, user_id: uuid.UUID, listing_id: uuid.UUID, data: ListingUpdate) -> FoodListing:
        listing = self.get_by_id(listing_id)
        seller = self.db.query(Seller).filter(Seller.id == listing.seller_id).first()
        if not seller or seller.user_id != user_id:
            raise ForbiddenError("Only the owning seller can modify this listing")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(listing, field, value)
        self.db.commit()
        self.db.refresh(listing)
        return listing

    def cancel(self, user_id: uuid.UUID, listing_id: uuid.UUID, is_admin: bool = False) -> FoodListing:
        listing = self.get_by_id(listing_id)
        seller = self.db.query(Seller).filter(Seller.id == listing.seller_id).first()
        if not is_admin and (not seller or seller.user_id != user_id):
            raise ForbiddenError("Not authorized to cancel this listing")

        listing.status = "cancelled"
        record_audit(self.db, "food_listing", listing.id, "cancel", actor_id=user_id)
        self.db.commit()
        self.db.refresh(listing)
        return listing
