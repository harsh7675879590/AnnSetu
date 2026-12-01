"""NGO donation workflow and meal credit management service."""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.donations.models import Donation
from app.modules.donations.schemas import DonationCreate
from app.modules.sellers.models import Seller


class DonationService:
    """Coordinates FSSAI-compliant surplus food donations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_donation(self, seller_user_id: uuid.UUID, data: DonationCreate) -> Donation:
        seller = self.db.query(Seller).filter(Seller.user_id == seller_user_id).first()
        if not seller:
            raise NotFoundError("Seller")
        donation = Donation(
            seller_id=seller.id,
            partner_id=data.partner_id,
            listing_id=data.listing_id,
            quantity=data.quantity,
            safety_status="pending",
        )
        self.db.add(donation)
        self.db.commit()
        self.db.refresh(donation)
        return donation
