# AnnSetu — Third-Party Integrations (`integrations.md`)

> Configuration, data contracts, failure handling, and webhook setup for all external services connected to AnnSetu.

---

## 1. Integration Matrix

| Service | Purpose | SDK / Protocol | Phase |
|---|---|---|---|
| **Razorpay** | UPI, cards, netbanking checkout & refunds | `razorpay` Python SDK + Webhooks | Phase 1 |
| **Firebase Cloud Messaging (FCM)** | Real-time push notifications (OTP, expiring deals, waste alerts) | `firebase-admin` SDK | Phase 2 |
| **Google Maps / Mappls** | Pin drop geocoding, customer map tiles, distance matrix | REST API / React Native Maps | Phase 2 |
| **SMS Gateway (MSG91 / Twilio)** | Delivery of 6-digit login OTPs to `+91` numbers | HTTPS REST via Celery | Phase 1 |
| **S3-Compatible Object Storage** | Food dish photos, FSSAI docs, ML `.joblib` artifacts | `boto3` (presigned URLs) | Phase 1 |
| **OpenAI API** | Seller assistant Q&A, OCR/Vision menu & label scanning | `openai` Python SDK | Phase 3 |
| **Sentry & Prometheus** | Error alerting & API/worker latency metrics | `sentry-sdk`, `prometheus-fastapi-instrumentator` | Phase 2 |
| **ONDC Network** | Open Network for Digital Commerce food catalog interoperability | Beckn Protocol Adapter | Phase 4 |

---

## 2. Razorpay (Payments & Refunds)

- **Flow:**
  1. Customer reserves order → Backend calls `PaymentService.create_razorpay_order(amount_inr, order_id)`.
  2. Mobile app opens Razorpay Checkout using `razorpay_order_id`.
  3. On completion, app submits `razorpay_payment_id` + `razorpay_signature` to `POST /api/v1/payments/verify`.
  4. Backend also listens on `POST /api/v1/payments/webhook` for `payment.captured` and `payment.failed` as a reliability fallback if the user's network drops mid-redirect.
- **Refunds:** Triggered automatically when a seller cancels an already-paid listing via `PaymentService.initiate_refund()`.

---

## 3. Firebase Cloud Messaging (FCM)

- **Setup:** Place service account JSON at `FIREBASE_CREDENTIALS_PATH` (never commit to Git).
- **Device Tokens:** Mobile app registers/refreshes its FCM device token upon login (`PATCH /api/v1/users/me/device-token`).
- **Notification Types:**
  - `order_confirmed`: Sent immediately with `pickup_code` and seller name.
  - `listing_expiring`: Sent via Celery batch to opted-in customers within `3 km` of an unsold listing with `< 45 mins` left.
  - `waste_alert`: Sent to sellers when `inventory_batches.use_by` is within 24 hours.

---

## 4. Google Maps / Mappls (India Geolocation)

- **Seller Onboarding:** Converts seller street address to `(lat, lng)` and lets the seller drag a map pin for exact kitchen entrance accuracy (critical for pickup-only flows).
- **Mappls Consideration:** Mappls (MapmyIndia) offers strong India-specific building/pincode granularity and cost predictability for high-volume Indian map loads.
- **Rate Control:** Geocode only once on seller onboarding/address edit and store `GEOMETRY(Point, 4326)` in `sellers.location`.

---

## 5. S3-Compatible Storage (Media & Model Artifacts)

- **Direct Browser/App Uploads:** Backend issues short-lived **S3 Presigned PUT URLs** (`60s` expiry, max `5 MB`, MIME `image/jpeg|png|webp`) so image uploads do not bottleneck FastAPI workers.
- **Bucket Structure:**
  - `listings/{seller_id}/{uuid}.webp` (public-read via CDN)
  - `fssai/{seller_id}/{uuid}.pdf` (private bucket; admin access via presigned GET URL only)
  - `models/{seller_id}/demand_v1.joblib` (private)

---

## 6. OpenAI API & Vision/OCR (Phase 3)

- **Timeouts & Fallbacks:** Enforce a `15s` timeout on all LLM/Vision calls. If OpenAI is unreachable or rate-limited, seller listing creation must degrade gracefully to manual entry without blocking marketplace operations.

---

## 7. ONDC Interoperability (Phase 4)

- Map AnnSetu's `sellers` and `food_listings` schemas to Beckn protocol `on_search`, `select`, `init`, `confirm`, and `status` callbacks so ONDC buyer apps can discover nearby surplus meals without duplicating seller onboarding.
