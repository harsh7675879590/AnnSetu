"""Pydantic schemas for seller and platform analytics."""

from pydantic import BaseModel


class PlatformKPIs(BaseModel):
    total_sellers: int
    verified_sellers: int
    active_listings: int
    completed_orders: int
