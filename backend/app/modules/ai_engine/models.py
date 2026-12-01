"""SQLAlchemy ORM models for sales history and ML demand/waste predictions."""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SalesHistory(Base):
    """Historical listing transaction records used to train demand models."""

    __tablename__ = "sales_history"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    seller_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sellers.id"), nullable=False)
    listing_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("food_listings.id"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    sold_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )


class Prediction(Base):
    """Nightly demand and waste risk forecasts per seller."""

    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    seller_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("sellers.id"), nullable=False)
    predicted_demand: Mapped[int | None] = mapped_column(Integer, nullable=True)
    predicted_waste: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    model_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
