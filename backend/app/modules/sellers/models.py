"""SQLAlchemy ORM model for verified sellers and PostGIS location."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

try:
    from geoalchemy2 import Geometry

    _LocationType = Geometry(geometry_type="POINT", srid=4326)
except ImportError:
    _LocationType = Text


class Seller(Base):
    """Represents a restaurant, bakery, cloud kitchen, or grocery partner."""

    __tablename__ = "sellers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    business_name: Mapped[str] = mapped_column(String(200), nullable=False)
    fssai_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    fssai_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str | None] = mapped_column(_LocationType, nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pincode: Mapped[str | None] = mapped_column(String(10), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
