"""Aggregation queries for seller profitability and platform KPIs."""

from sqlalchemy.orm import Session

from app.modules.analytics.schemas import PlatformKPIs
from app.modules.marketplace.models import FoodListing
from app.modules.orders.models import Order
from app.modules.sellers.models import Seller


class AnalyticsService:
    """Computes operational metrics for Admin and Seller dashboards."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_platform_kpis(self) -> PlatformKPIs:
        total_sellers = self.db.query(Seller).count()
        verified_sellers = self.db.query(Seller).filter(Seller.fssai_verified.is_(True)).count()
        active_listings = self.db.query(FoodListing).filter(FoodListing.status == "active").count()
        completed_orders = self.db.query(Order).filter(Order.status == "picked_up").count()
        return PlatformKPIs(
            total_sellers=total_sellers,
            verified_sellers=verified_sellers,
            active_listings=active_listings,
            completed_orders=completed_orders,
        )
