"""Firebase Cloud Messaging (FCM) push notification adapter."""

import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    import firebase_admin
    from firebase_admin import credentials, messaging
except ImportError:
    firebase_admin = None
    credentials = None
    messaging = None


class NotificationClient:
    """Sends push notifications to customer and seller mobile devices."""

    def __init__(self) -> None:
        if firebase_admin is not None and not firebase_admin._apps:
            try:
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)
            except Exception as exc:  # Avoid crashing local startup when cert file is absent
                logger.warning("Firebase not initialized: %s", exc)

    def send_to_device(
        self, fcm_token: str, title: str, body: str, data: dict[str, str] | None = None
    ) -> Any:
        """Dispatch a single FCM push message."""
        if messaging is None or not firebase_admin._apps:
            logger.info("FCM skipped (unconfigured): %s -> %s", title, body)
            return None
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=data or {},
            token=fcm_token,
        )
        return messaging.send(message)

    def notify_order_confirmed(self, fcm_token: str, pickup_code: str, seller_name: str) -> Any:
        return self.send_to_device(
            fcm_token,
            title="Order Confirmed",
            body=f"Your pickup code is {pickup_code}. Head to {seller_name}.",
            data={"type": "order_confirmed", "pickup_code": pickup_code},
        )
