# AnnSetu — Authentication & Security (`authentication-and-security.md`)

> Security architecture covering Phone OTP authentication, JWT lifecycle, Role-Based Access Control (RBAC), FSSAI verification gates, payment integrity, and data protection.

---

## 1. Authentication Flows

### 1.1 Phone + OTP Login (Customers & Sellers)
1. Client calls `POST /api/v1/auth/send-otp` with E.164 phone number (`+91...`).
2. Backend generates a cryptographically random 6-digit OTP (`secrets.randbelow`), hashes it, and stores it in **Redis** under `otp:{phone}` with a **5-minute TTL** and attempt counter (`max 3` tries).
3. Rate limit: max `3` OTP requests per phone per 15 minutes and per IP to prevent SMS flooding.
4. On `POST /api/v1/auth/verify-otp`, backend validates OTP hash, deletes Redis key immediately (single-use), and issues a signed JWT.

### 1.2 JWT Token Strategy
- **Algorithm:** `HS256` (or `RS256` in production) signed with `SECRET_KEY` (minimum 256-bit entropy).
- **Claims:** `sub` (`user.id`), `role` (`customer` | `seller` | `admin` | `ngo`), `exp`, `iat`, `jti`.
- **Expiration:** Short-lived access token (`15–60 min` in production; configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`) paired with rotating refresh tokens stored hashed in Redis/DB.
- **Revocation:** Maintain a Redis token denylist (`jti`) for explicit logout or compromised account lockouts.

---

## 2. Role-Based Access Control (RBAC)

| Role | Allowed Capabilities | Explicitly Denied |
|---|---|---|
| `customer` | Browse nearby listings, place orders, view own orders, initiate payments | Create listings, verify sellers, confirm pickups |
| `seller` | Manage own profile, create/edit own listings (if `fssai_verified`), confirm pickup OTPs for own orders, view own analytics | Modify other sellers' listings, self-approve FSSAI, access admin panel |
| `ngo` | View/claim surplus `donations`, confirm donation safety receipt | Commercial pricing overrides, admin functions |
| `admin` | Approve/reject `sellers.fssai_verified`, moderate any listing, inspect audit logs | Direct mutation of payment records outside refund APIs |

### Ownership Enforcement Rule
Every endpoint taking `{seller_id}`, `{listing_id}`, or `{order_id}` MUST verify ownership against `current_user.id` unless `current_user.role == 'admin'`. Never rely solely on frontend hiding.

---

## 3. Food Safety & Regulatory Security (FSSAI 2019)

- **Hard Gate on Publishing:** `ListingService.create()` rejects any request where `seller.fssai_verified == False` with `403 Forbidden`.
- **Pickup OTP Integrity:** `orders.pickup_code` is generated server-side (`6` digits), hidden from sellers until arrival, and validated atomically during `confirm-pickup`. Failed OTP guesses are rate-limited (`max 5` attempts per order).
- **Time-Boxed Consumption:** Listings automatically expire at `pickup_deadline` via Celery so stale food cannot be reserved past safe holding windows.

---

## 4. Payment & Webhook Security

- **Zero Trust on Client Totals:** `OrderService.place()` computes `total_amount = listing.discounted_price * order.quantity` strictly on the server—never trusting client-submitted prices.
- **Razorpay Signature Verification:** Verify HMAC-SHA256 `razorpay_signature` via `client.utility.verify_payment_signature(...)` before transitioning an order to `confirmed`.
- **Webhook Authenticity:** `/api/v1/payments/webhook` validates the `X-Razorpay-Signature` header using `RAZORPAY_WEBHOOK_SECRET` and checks idempotency keys so duplicate webhook deliveries never double-confirm or double-refund.

---

## 5. Infrastructure & Data Hardening

- **Secrets Management:** Never commit `.env` or `firebase-credentials.json` to Git; inject via AWS Secrets Manager / Azure Key Vault in production.
- **Transport & Headers:** Enforce HTTPS (TLS 1.3), HSTS, strict CORS allowlists (replace `allow_origins=["*"]` in production with explicit web/admin domains).
- **Input & Query Safety:** Parameterized SQLAlchemy queries everywhere (no string-formatted SQL); strict Pydantic type bounds on coordinates (`lat ∈ [-90, 90]`, `lng ∈ [-180, 180]`, `radius_km ≤ 25`).
- **PII Protection:** Mask phone numbers and emails in application logs and Sentry error payloads (`send_default_pii=False`).
