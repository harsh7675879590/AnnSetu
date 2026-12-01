# AnnSetu — Project Implementation Plan (`project-implementation.md`)

> Detailed 16-week execution roadmap from pilot validation in Ahmedabad to multi-city AI intelligence and EcoSous B2B exchange.

---

## Phase Overview

| Phase | Timeline | Goal | Exit Criteria |
|---|---|---|---|
| **Phase 1: Validation** | Weeks 1–4 | Core pickup marketplace loop | End-to-end listing → order → Razorpay → OTP pickup |
| **Phase 2: Marketplace** | Weeks 5–6 | Discovery, push alerts & admin moderation | PostGIS radius feed + FCM + FSSAI admin approval live |
| **Phase 3: Intelligence** | Weeks 7–10 | Demand, waste & dynamic pricing AI | XGBoost pipeline trained on pilot `sales_history` |
| **Phase 4: Expansion** | Weeks 11–16 | EcoSous B2B, NGOs & meal credits | Ingredient matching, NGO safety flow, multi-outlet |

---

## Phase 1 — Core Validation (Weeks 1–4)

### Deliverables
- **Week 1:** Docker Compose (`postgis`, `redis`, `backend`), `database/schema.sql`, Alembic initial migration, FastAPI skeleton + `/health`.
- **Week 2:** Phone + OTP auth (`users`, Redis OTP store, JWT issuance), seller onboarding endpoint (`sellers` + FSSAI fields).
- **Week 3:** `food_listings` CRUD, atomic `orders` reservation (`FOR UPDATE`), 6-digit `pickup_code` generation and verification endpoint.
- **Week 4:** Razorpay order creation + signature verification + webhook handler; basic Next.js seller login & "Create Listing / Verify OTP" views; Expo customer auth & checkout flow.

---

## Phase 2 — Marketplace & Pilot Launch (Weeks 5–6)

### Deliverables
- **Week 5:**
  - PostGIS `ST_DWithin` `/listings/nearby` with `is_veg`, `max_price`, and radius filtering.
  - Firebase Cloud Messaging (FCM) notifications (`order_confirmed`, `listing_expiring`).
  - Celery Beat job to expire listings past `pickup_deadline` and release unpaid reservations.
- **Week 6:**
  - Admin Panel (`/admin/sellers`, `/admin/listings`) for FSSAI verification.
  - Sentry + Prometheus instrumentation.
  - **Pilot Launch:** Onboard 10–15 restaurants/bakeries in one Ahmedabad neighbourhood (e.g., Navrangpura / Prahlad Nagar).

---

## Phase 3 — Intelligence Layer (Weeks 7–10)

### Deliverables
- **Week 7:** Collect and clean pilot `sales_history` and `waste_records`; build automated feature engineering pipeline.
- **Week 8:** Train and deploy `DemandPredictor` (`XGBRegressor`) + nightly Celery training task writing to `predictions`.
- **Week 9:** Launch `DynamicPricingEngine` advisory widget in Seller Dashboard (`/dashboard/listings/new`) and `waste_alert` push notifications.
- **Week 10:** Launch `ingredients` + `inventory_batches` tracking in Seller Dashboard + Seller Profitability & Analytics charts.

---

## Phase 4 — Circular Economy Expansion (Weeks 11–16)

### Deliverables
- **Weeks 11–12:** EcoSous B2B Ingredient Exchange (`ExchangeMatcher`, ingredient offer/need posting, seller-to-seller matching).
- **Weeks 13–14:** NGO partner portal + `donations` safety workflow compliant with FSSAI 2019 surplus regulations + `meal_credits` CSR sponsorship module.
- **Weeks 15–16:** Multi-outlet seller management, ONDC network participant adapter evaluation, and second-city rollout playbook.
