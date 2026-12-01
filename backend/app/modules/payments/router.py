"""API router for the payments module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError
from app.core.permissions import require_roles
from app.database.session import get_db
from app.integrations.razorpay.client import RazorpayClient
from app.modules.payments.schemas import CreatePaymentOrderRequest, VerifyPaymentRequest
from app.modules.payments.service import PaymentService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the payments module."""
    return {"module": "payments", "status": "ok"}


@router.post("/create-order")
def create_payment_order(
    data: CreatePaymentOrderRequest,
    payload: dict[str, Any] = Depends(require_roles("customer")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return PaymentService(db).create_payment_order(uuid.UUID(payload["sub"]), data.order_id)


@router.post("/verify")
def verify_payment(
    data: VerifyPaymentRequest,
    payload: dict[str, Any] = Depends(require_roles("customer")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    return PaymentService(db).verify_payment(uuid.UUID(payload["sub"]), data)


@router.post("/webhook")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(default=""),
) -> dict[str, str]:
    raw_body = await request.body()
    if not RazorpayClient().verify_webhook_signature(raw_body, x_razorpay_signature):
        raise BadRequestError("Invalid webhook signature", "INVALID_WEBHOOK")
    return {"status": "accepted"}
