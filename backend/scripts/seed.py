"""Seed script for local Ahmedabad pilot development data."""

from datetime import UTC, datetime, timedelta

from app.database.session import SessionLocal
from app.modules.marketplace.models import FoodListing
from app.modules.sellers.models import Seller
from app.modules.users.models import User


def run_seed() -> None:
    """Insert a sample verified seller and surplus meal listing if not present."""
    db = SessionLocal()
    try:
        phone = "+919876543210"
        user = db.query(User).filter(User.phone == phone).first()
        if not user:
            user = User(name="Sabarmati Spice Owner", phone=phone, role="seller")
            db.add(user)
            db.flush()

        seller = db.query(Seller).filter(Seller.user_id == user.id).first()
        if not seller:
            seller = Seller(
                user_id=user.id,
                business_name="Sabarmati Spice Kitchen",
                fssai_number="10724001000123",
                fssai_verified=True,
                address="CG Road, Navrangpura",
                city="Ahmedabad",
                pincode="380009",
            )
            db.add(seller)
            db.flush()

        existing_listing = (
            db.query(FoodListing).filter(FoodListing.seller_id == seller.id).first()
        )
        if not existing_listing:
            db.add(
                FoodListing(
                    seller_id=seller.id,
                    food_name="Gujarati Thali Surplus Box",
                    description="Freshly packed dal, sabzi, 4 rotis, rice, and chaas",
                    quantity=10,
                    quantity_remaining=10,
                    original_price=220.00,
                    discounted_price=99.00,
                    pickup_deadline=datetime.now(UTC) + timedelta(hours=3),
                    is_veg=True,
                    allergen_info="Dairy, Gluten",
                )
            )
        db.commit()
        print("Seed completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
