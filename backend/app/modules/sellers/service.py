"""Seller onboarding and admin FSSAI verification service."""

import uuid

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.database.audit import record_audit
from app.modules.sellers.models import Seller
from app.modules.sellers.schemas import SellerOnboardRequest, SellerVerifyRequest


class SellerService:
    """Manages seller profiles and FSSAI compliance gates."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def onboard(self, user_id: uuid.UUID, data: SellerOnboardRequest) -> Seller:
        existing = self.db.query(Seller).filter(Seller.fssai_number == data.fssai_number).first()
        if existing:
            raise ConflictError("FSSAI number already registered", "FSSAI_EXISTS")

        # PostGIS expects POINT(longitude latitude)
        point_wkt = f"SRID=4326;POINT({data.lng} {data.lat})"
        seller = Seller(
            user_id=user_id,
            business_name=data.business_name,
            fssai_number=data.fssai_number,
            address=data.address,
            city=data.city,
            pincode=data.pincode,
            location=func.ST_GeogFromText(point_wkt) if hasattr(func, "ST_GeogFromText") else point_wkt,
        )
        self.db.add(seller)
        self.db.flush()
        record_audit(self.db, "seller", seller.id, "onboard", actor_id=user_id)
        self.db.commit()
        self.db.refresh(seller)
        return seller

    def get_by_user(self, user_id: uuid.UUID) -> Seller:
        seller = self.db.query(Seller).filter(Seller.user_id == user_id).first()
        if not seller:
            raise NotFoundError("Seller")
        return seller

    def verify_fssai(
        self, seller_id: uuid.UUID, admin_id: uuid.UUID, data: SellerVerifyRequest
    ) -> Seller:
        seller = self.db.query(Seller).filter(Seller.id == seller_id).first()
        if not seller:
            raise NotFoundError("Seller")
        old_val = {"fssai_verified": seller.fssai_verified}
        seller.fssai_verified = data.fssai_verified
        record_audit(
            self.db,
            "seller",
            seller.id,
            "verify_fssai",
            actor_id=admin_id,
            old_values=old_val,
            new_values={"fssai_verified": data.fssai_verified, "notes": data.notes},
        )
        self.db.commit()
        self.db.refresh(seller)
        return seller
