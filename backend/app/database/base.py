"""SQLAlchemy Declarative Base shared by all domain modules."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all AnnSetu ORM models."""
