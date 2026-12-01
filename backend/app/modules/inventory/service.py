"""Inventory and batch expiry tracking service."""

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.inventory.models import Ingredient, InventoryBatch
from app.modules.inventory.schemas import BatchCreate, IngredientCreate
from app.modules.sellers.models import Seller


class InventoryService:
    """Manages seller ingredient stock and expiry batches."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def add_ingredient(self, seller_user_id: uuid.UUID, data: IngredientCreate) -> Ingredient:
        seller = self.db.query(Seller).filter(Seller.user_id == seller_user_id).first()
        if not seller:
            raise NotFoundError("Seller")
        ingredient = Ingredient(
            seller_id=seller.id,
            ingredient_name=data.ingredient_name,
            quantity=data.quantity,
            unit=data.unit,
        )
        self.db.add(ingredient)
        self.db.commit()
        self.db.refresh(ingredient)
        return ingredient

    def add_batch(self, data: BatchCreate) -> InventoryBatch:
        batch = InventoryBatch(
            ingredient_id=data.ingredient_id,
            received_at=data.received_at,
            use_by=data.use_by,
            storage_conditions=data.storage_conditions,
            quantity=data.quantity,
        )
        self.db.add(batch)
        self.db.commit()
        self.db.refresh(batch)
        return batch
