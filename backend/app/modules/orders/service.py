"""Atomic order reservation, pickup OTP verification, and cancellation service."""

import secrets
import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.database.audit import record_audit
from app.modules.marketplace.models import FoodListing
from app.modules.orders.models import Order, PickupRecord
from app.modules.orders.schemas import OrderCreate
from app.modules.sellers.models import Seller


class OrderService:
    """Manages atomic meal reservations and pickup fulfillment."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def place(self, customer_id: uuid.UUID, data: OrderCreate) -> Order:
        # Row-level lock prevents concurrent overselling of remaining portions
        listing = (
            self.db.query(FoodListing)
            .filter(FoodListing.id == data.listing_id)
            .with_for_update()
            .first()
        )
        if not listing:
            raise NotFoundError("FoodListing")
        if listing.status != "active" or listing.pickup_deadline <= datetime.now(UTC):
            raise BadRequestError("Listing is no longer active", "LISTING_EXPIRED")
        if listing.quantity_remaining < data.quantity:
            raise ConflictError("Insufficient remaining quantity", "INSUFFICIENT_STOCK")

        listing.quantity_remaining -= data.quantity
        if listing.quantity_remaining == 0:
            listing.status = "sold_out"

        total_amount = Decimal(str(listing.discounted_price)) * data.quantity
        pickup_code = f"{secrets.randbelow(1_000_000):06d}"

        order = Order(
            customer_id=customer_id,
            listing_id=listing.id,
            quantity=data.quantity,
            total_amount=float(total_amount),
            status="pending",
            pickup_code=pickup_code,
        )
        self.db.add(order)
        self.db.flush()
        record_audit(self.db, "order", order.id, "create", actor_id=customer_id)
        self.db.commit()
        self.db.refresh(order)
        return order

    def confirm_pickup(self, seller_user_id: uuid.UUID, order_id: uuid.UUID, otp: str) -> Order:
        order = self.db.query(Order).filter(Order.id == order_id).with_for_update().first()
        if not order:
            raise NotFoundError("Order")

        listing = self.db.query(FoodListing).filter(FoodListing.id == order.listing_id).first()
        seller = self.db.query(Seller).filter(Seller.id == listing.seller_id).first() if listing else None
        if not seller or seller.user_id != seller_user_id:
            raise ForbiddenError("Only the fulfilling seller can confirm pickup")

        if order.status not in {"confirmed", "ready", "pending"}:
            raise BadRequestError("Order cannot be picked up in its current state", "INVALID_STATUS")
        if order.pickup_code != otp:
            raise BadRequestError("Invalid pickup OTP", "INVALID_PICKUP_OTP")

        order.status = "picked_up"
        order.picked_up_at = datetime.now(UTC)
        self.db.add(
            PickupRecord(
                order_id=order.id,
                pickup_code=otp,
                verified_by_user_id=seller_user_id,
            )
        )
        record_audit(self.db, "order", order.id, "confirm_pickup", actor_id=seller_user_id)
        self.db.commit()
        self.db.refresh(order)
        return order

    def get_customer_orders(self, customer_id: uuid.UUID) -> list[Order]:
        return (
            self.db.query(Order)
            .filter(Order.customer_id == customer_id)
            .order_by(Order.created_at.desc())
            .all()
        )

    def get_seller_orders(self, seller_user_id: uuid.UUID) -> list[Order]:
        seller = self.db.query(Seller).filter(Seller.user_id == seller_user_id).first()
        if not seller:
            raise NotFoundError("Seller")
        return (
            self.db.query(Order)
            .join(FoodListing, Order.listing_id == FoodListing.id)
            .filter(FoodListing.seller_id == seller.id)
            .order_by(Order.created_at.desc())
            .all()
        )
