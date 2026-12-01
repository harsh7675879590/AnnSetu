"""Razorpay checkout, signature verification, webhook HMAC, and refund adapter."""

import hashlib
import hmac
from typing import Any

from app.core.config import settings

try:
    import razorpay
except ImportError:
    razorpay = None


class RazorpayClient:
    """Wrapper around the Razorpay Python SDK."""

    def __init__(self) -> None:
        self._client = (
            razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            if razorpay is not None and settings.RAZORPAY_KEY_ID
            else None
        )

    def create_order(self, amount_inr: float, receipt_id: str) -> dict[str, Any]:
        """Create a Razorpay order in paise."""
        if self._client is None:
            raise RuntimeError("Razorpay client is not configured or SDK is not installed")
        return self._client.order.create(
            {
                "amount": int(round(amount_inr * 100)),
                "currency": "INR",
                "receipt": receipt_id,
                "payment_capture": 1,
            }
        )

    def verify_signature(
        self, razorpay_order_id: str, razorpay_payment_id: str, signature: str
    ) -> bool:
        """Verify client checkout HMAC-SHA256 payment signature."""
        message = f"{razorpay_order_id}|{razorpay_payment_id}".encode("utf-8")
        expected = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode("utf-8"),
            message,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    def verify_webhook_signature(self, raw_body: bytes, signature_header: str) -> bool:
        """Verify X-Razorpay-Signature against raw request bytes."""
        expected = hmac.new(
            settings.RAZORPAY_WEBHOOK_SECRET.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature_header)

    def initiate_refund(self, payment_id: str, amount_inr: float) -> dict[str, Any]:
        """Trigger a refund for a captured Razorpay payment."""
        if self._client is None:
            raise RuntimeError("Razorpay client is not configured or SDK is not installed")
        return self._client.payment.refund(payment_id, {"amount": int(round(amount_inr * 100))})
