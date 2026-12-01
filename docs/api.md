# AnnSetu — REST API Specification (`api.md`)

> FastAPI v1 REST API contract, authentication headers, endpoint definitions, request/response schemas, and error handling conventions.

- **Base URL (Local):** `http://localhost:8000/api/v1`
- **Interactive Docs:** `http://localhost:8000/docs` (Swagger UI) & `/redoc`
- **Health Check:** `GET /health` → `{"status": "ok", "service": "AnnSetu API"}`

---

## 1. Authentication & Standard Headers

Protected endpoints require a Bearer JWT token issued by `/api/v1/auth/*`:
```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Standard Error Format
```json
{
  "detail": "Listing has expired or insufficient remaining quantity",
  "error_code": "LISTING_UNAVAILABLE"
}
```

| HTTP Status | Meaning |
|---|---|
| `200` / `201` | Success / Resource Created |
| `400` | Validation or business rule error (e.g., invalid OTP, expired listing) |
| `401` | Missing, expired, or invalid JWT |
| `403` | Insufficient role permission (e.g., customer calling seller endpoint, unverified FSSAI) |
| `404` | Resource not found |
| `409` | Concurrency conflict (e.g., oversell prevented) |
| `429` | Rate limit exceeded |

---

## 2. Auth Endpoints (`/api/v1/auth`)

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/auth/register` | Public | Register user (`customer`, `seller`, `ngo`) |
| `POST` | `/auth/login` | Public | Login with credentials |
| `POST` | `/auth/send-otp` | Public | Dispatch 6-digit SMS OTP via Redis TTL (5 min) |
| `POST` | `/auth/verify-otp` | Public | Verify OTP and return JWT `access_token` |

#### Example: `POST /api/v1/auth/verify-otp`
```json
// Request
{
  "phone": "+919876543210",
  "otp": "482910"
}

// Response (200 OK)
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "b1a7c8d0-...",
    "name": "Aarav Patel",
    "role": "customer"
  }
}
```

---

## 3. Sellers Endpoints (`/api/v1/sellers`)

| Method | Path | Role | Description |
|---|---|---|---|
| `POST` | `/sellers/onboard` | `seller` | Submit business details, FSSAI number, and lat/lng |
| `GET` | `/sellers/me` | `seller` | Get current seller profile & verification status |
| `PATCH` | `/sellers/{seller_id}/verify` | `admin` | Approve or reject FSSAI verification (`fssai_verified`) |
| `GET` | `/sellers/{seller_id}/analytics` | `seller` | Revenue, kg saved, and sell-through metrics |

---

## 4. Food Listings Endpoints (`/api/v1/listings`)

| Method | Path | Role | Description |
|---|---|---|---|
| `POST` | `/listings/` | `seller` (verified) | Create a surplus food listing |
| `GET` | `/listings/nearby` | `customer` / Public | Geospatial search via PostGIS (`lat`, `lng`, `radius_km`, `is_veg`, `max_price`) |
| `GET` | `/listings/{listing_id}` | Public | Fetch single listing details + seller FSSAI info |
| `PATCH` | `/listings/{listing_id}` | `seller` (owner) | Update remaining quantity or discounted price |
| `DELETE` | `/listings/{listing_id}` | `seller` / `admin` | Cancel listing |

#### Example: `GET /api/v1/listings/nearby?lat=23.0225&lng=72.5714&radius_km=3.0&is_veg=true`
```json
[
  {
    "id": "7f3c2a10-...",
    "seller_id": "12e4a8b1-...",
    "business_name": "Sabarmati Spice Kitchen",
    "fssai_verified": true,
    "food_name": "Gujarati Thali Surplus Box",
    "quantity_remaining": 4,
    "original_price": 220.00,
    "discounted_price": 99.00,
    "pickup_deadline": "2026-12-01T16:30:00Z",
    "is_veg": true,
    "allergen_info": "Dairy, Gluten",
    "distance_km": 0.85,
    "status": "active"
  }
]
```

---

## 5. Orders & Pickup Endpoints (`/api/v1/orders`)

| Method | Path | Role | Description |
|---|---|---|---|
| `POST` | `/orders/` | `customer` | Reserve quantity atomically and generate 6-digit `pickup_code` |
| `POST` | `/orders/{order_id}/confirm-pickup` | `seller` | Validate `otp` (`pickup_code`) and mark order `picked_up` |
| `GET` | `/orders/my-orders` | `customer` | List authenticated customer's orders |
| `GET` | `/orders/seller/{seller_id}` | `seller` | List incoming orders for seller fulfillment |
| `POST` | `/orders/{order_id}/cancel` | `customer` / `seller` | Cancel order before pickup window closes & restore stock |

---

## 6. Payments Endpoints (`/api/v1/payments`)

| Method | Path | Role | Description |
|---|---|---|---|
| `POST` | `/payments/create-order` | `customer` | Generate `razorpay_order_id` for a reserved order |
| `POST` | `/payments/verify` | `customer` | Verify `razorpay_signature` and confirm order |
| `POST` | `/payments/webhook` | Public (HMAC) | Handle Razorpay async webhook events (`payment.captured`, `refund.processed`) |

---

## 7. ML, Pricing & EcoSous Exchange Endpoints (`/api/v1/ml`)

| Method | Path | Role | Description |
|---|---|---|---|
| `GET` | `/ml/demand-forecast/{seller_id}` | `seller` | Next-day predicted meal demand & waste risk |
| `POST` | `/ml/suggest-price` | `seller` | Dynamic markdown recommendation based on urgency & stock |
| `POST` | `/ml/exchange/match` | `seller` | Find hyperlocal B2B ingredient matches (`ExchangeMatcher`) |
