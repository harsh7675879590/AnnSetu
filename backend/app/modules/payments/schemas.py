"""Pydantic schemas for payments."""

import uuid

from pydantic import BaseModel


class CreatePaymentOrderRequest(BaseModel):
    order_id: uuid.UUID


class VerifyPaymentRequest(BaseModel):
    order_id: uuid.UUID
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
