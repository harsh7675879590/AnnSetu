"""API router for the inventory module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.inventory.schemas import IngredientCreate, IngredientOut
from app.modules.inventory.service import InventoryService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the inventory module."""
    return {"module": "inventory", "status": "ok"}


@router.post("/ingredients", response_model=IngredientOut)
def create_ingredient(
    data: IngredientCreate,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return InventoryService(db).add_ingredient(uuid.UUID(payload["sub"]), data)
