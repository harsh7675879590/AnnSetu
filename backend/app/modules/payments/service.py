"""Payment initiation, signature verification, and webhook processing."""

import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.integrations.razorpay.client import RazorpayClient
from app.modules.orders.models import Order
from app.modules.payments.models import Payment
from app.modules.payments.schemas import VerifyPaymentRequest


class PaymentService:
    """Coordinates Razorpay payments with Order state transitions."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.razorpay = RazorpayClient()

    def create_payment_order(self, customer_id: uuid.UUID, order_id: uuid.UUID) -> dict[str, Any]:
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise NotFoundError("Order")
        if order.customer_id != customer_id:
            raise ForbiddenError("Cannot pay for another user's order")

        rzp_order = self.razorpay.create_order(float(order.total_amount), str(order.id))
        payment = Payment(
            order_id=order.id,
            razorpay_order_id=rzp_order["id"],
            amount=float(order.total_amount),
            status="pending",
        )
        self.db.add(payment)
        self.db.commit()
        return rzp_order

    def verify_payment(self, customer_id: uuid.UUID, data: VerifyPaymentRequest) -> dict[str, str]:
        order = self.db.query(Order).filter(Order.id == data.order_id).first()
        if not order:
            raise NotFoundError("Order")
        if order.customer_id != customer_id:
            raise ForbiddenError("Cannot verify another user's order")

        if not self.razorpay.verify_signature(
            data.razorpay_order_id, data.razorpay_payment_id, data.razorpay_signature
        ):
            raise BadRequestError("Invalid Razorpay signature", "INVALID_SIGNATURE")

        payment = (
            self.db.query(Payment)
            .filter(Payment.order_id == order.id, Payment.razorpay_order_id == data.razorpay_order_id)
            .first()
        )
        if payment:
            payment.razorpay_payment_id = data.razorpay_payment_id
            payment.status = "paid"
        order.status = "confirmed"
        self.db.commit()
        return {"status": "confirmed", "order_id": str(order.id)}
