"""API router for the orders module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.session import get_db
from app.modules.orders.schemas import OrderCreate, OrderOut, PickupConfirmRequest
from app.modules.orders.service import OrderService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the orders module."""
    return {"module": "orders", "status": "ok"}


@router.post("/", response_model=OrderOut)
def place_order(
    data: OrderCreate,
    payload: dict[str, Any] = Depends(require_roles("customer")),
    db: Session = Depends(get_db),
) -> Any:
    return OrderService(db).place(uuid.UUID(payload["sub"]), data)


@router.post("/{order_id}/confirm-pickup", response_model=OrderOut)
def confirm_pickup(
    order_id: uuid.UUID,
    data: PickupConfirmRequest,
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return OrderService(db).confirm_pickup(uuid.UUID(payload["sub"]), order_id, data.otp)


@router.get("/my-orders", response_model=list[OrderOut])
def my_orders(
    payload: dict[str, Any] = Depends(require_roles("customer")),
    db: Session = Depends(get_db),
) -> Any:
    return OrderService(db).get_customer_orders(uuid.UUID(payload["sub"]))


@router.get("/seller", response_model=list[OrderOut])
def seller_orders(
    payload: dict[str, Any] = Depends(require_roles("seller")),
    db: Session = Depends(get_db),
) -> Any:
    return OrderService(db).get_seller_orders(uuid.UUID(payload["sub"]))
