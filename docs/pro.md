# AnnSetu — Product Requirements & Strategy Document (`pro.md`)

> **Anna (Food) + Setu (Bridge)** — A hyperlocal food intelligence, surplus meal marketplace, and B2B ingredient redistribution platform built for India and designed for global circular food economies.

---

## 1. Executive Summary

AnnSetu bridges the gap between **food surplus** and **food demand** without stigma or operational bloat. India wastes roughly 68.8 million tonnes of food annually across retail, hospitality, and households, while millions seek affordable, nutritious daily meals.

AnnSetu addresses food waste at **three operational stages**:
1. **Pre-Kitchen (Preventive Intelligence):** Demand and waste forecasting to curb over-purchasing and overproduction.
2. **Post-Kitchen (B2C Surplus Marketplace):** Discounted, time-bound pickup reservations for safe, freshly prepared unsold meals.
3. **Cross-Business (EcoSous B2B Ingredient Exchange):** Hyperlocal matching of surplus raw ingredients between restaurants, cloud kitchens, grocers, and community kitchens.

---

## 2. Product Vision & Positioning

### 2.1 Core Positioning Principles
- **Dignified & Aspirational:** Positioned as *smart, sustainable, affordable food discovery* — never as charity or "food for the poor."
- **Pickup-First Economics:** Avoid building a costly last-mile delivery fleet at launch. Customers reserve and pick up within defined windows using a 6-digit OTP.
- **Data-Before-AI:** Launch a reliable marketplace first; collect real transaction history before rolling out predictive ML pricing and demand models.

### 2.2 Long-Term Horizon
- **Phase 1–2:** Hyperlocal B2C surplus meal marketplace (Pilot: Ahmedabad, Gujarat).
- **Phase 3:** AI-driven demand, waste forecasting, and dynamic markdown pricing.
- **Phase 4:** EcoSous B2B ingredient exchange, corporate-sponsored meal credits, NGO donation workflows, and ONDC network interoperability.

---

## 3. Target Personas

| Persona | Profile | Primary Pain Points | Value Proposition |
|---|---|---|---|
| **Customer (Consumer)** | Students, young professionals, families seeking budget-friendly quality meals | Rising dining costs; lack of transparent affordable meal options nearby | 30%–60% savings on fresh restaurant/bakery meals with guaranteed pickup slots |
| **Seller (Supply Partner)** | Restaurants, cafes, bakeries, cloud kitchens, grocery stores | End-of-day unsold inventory eroding margins; unpredictable daily demand | Recover sunk food costs, attract new footfall, reduce waste, gain demand insights |
| **NGO / Community Kitchen** | Verified charitable kitchens & food banks (FSSAI registered) | Unpredictable surplus sourcing; compliance & safety traceability overhead | Structured real-time surplus alerts, verified food safety logs, batch pickups |
| **Corporate Sponsor** | CSR teams & enterprises | Lack of measurable, transparent hunger-relief impact | Traceable `meal_credits` with verified redemption & ESG waste-saved metrics |
| **Platform Admin** | AnnSetu Operations & Compliance team | Onboarding fraud, unverified sellers, food safety violations | FSSAI verification queue, listing moderation, audit trails |

---

## 4. Functional Requirements

### 4.1 Customer Application (Mobile — React Native / Expo)
- **FR-C1:** Phone + OTP onboarding and profile management.
- **FR-C2:** Geospatial discovery of active listings within configurable radius (`1 km`–`10 km`, default `3 km`).
- **FR-C3:** Filtering by dietary preference (`veg` / `non-veg`), max price, pickup window, and allergen warnings.
- **FR-C4:** Real-time inventory reservation with countdown to `pickup_deadline`.
- **FR-C5:** Online payment via Razorpay or verified pay-at-pickup (configurable per seller).
- **FR-C6:** Order status tracking (`pending` → `confirmed` → `ready` → `picked_up`) with 6-digit pickup OTP.
- **FR-C7:** Push notifications for order confirmation, pickup reminders, and nearby expiring deals.

### 4.2 Seller Dashboard (Web — Next.js)
- **FR-S1:** Business registration with mandatory FSSAI license number and geolocation pin.
- **FR-S2:** Fast food listing creation (name, original price, discounted price, quantity, veg/non-veg, allergens, pickup deadline, photo).
- **FR-S3:** Order queue with one-click OTP verification to mark pickup complete.
- **FR-S4:** Ingredient inventory & batch expiry tracking (`use_by`, storage conditions).
- **FR-S5:** AI Insights tab (Phase 3): predicted daily demand, waste alerts, dynamic pricing suggestions, and profitability dashboard.
- **FR-S6:** EcoSous B2B Exchange tab (Phase 4): post surplus ingredients or browse nearby matched offers.

### 4.3 Admin Panel (Web — Next.js)
- **FR-A1:** FSSAI verification queue (approve/reject sellers with audit notes).
- **FR-A2:** Listing moderation & emergency takedown controls.
- **FR-A3:** NGO partner onboarding and donation safety compliance logs.
- **FR-A4:** Platform KPIs: GMV, active sellers, meals saved, kg of waste prevented, refund rate.

---

## 5. Non-Functional Requirements

| Category | Target Requirement |
|---|---|
| **Availability** | 99.5% uptime during peak meal windows (12:00–15:00 and 19:00–23:00 IST) |
| **API Latency** | `< 200ms` p95 for geospatial `/listings/nearby` queries |
| **Concurrency** | Atomic inventory decrement (`quantity_remaining`) to prevent overselling under concurrent orders |
| **Compliance** | Adherence to FSSAI *Recovery and Distribution of Surplus Food Regulations, 2019* |
| **Security** | JWT auth, TLS 1.3 in transit, Razorpay HMAC webhook verification, full audit logs |
| **Localization** | English + Gujarati + Hindi UI support roadmap for pilot expansion |

---

## 6. Business Model & Unit Economics

| Revenue Stream | Mechanism | Target Phase |
|---|---|---|
| **Transaction Commission** | 10%–15% take rate on completed B2C discounted orders | Phase 1+ |
| **Seller SaaS Subscription** | Monthly tier for demand forecasting, waste analytics, and multi-outlet management | Phase 3+ |
| **EcoSous B2B Exchange Fee** | 3%–5% facilitation fee on matched surplus ingredient trades | Phase 4 |
| **Sponsored Meal Credits** | B2B/CSR bulk purchase of redeemable meal vouchers | Phase 4 |
| **Enterprise Analytics** | Chain-level waste reduction and procurement optimization reports | Phase 4 |

---

## 7. Release Roadmap & Success Metrics (KPIs)

### Pilot: Ahmedabad, Gujarat (16-Week Plan)
- **Phase 1 (Weeks 1–4) — Validation:** Auth, seller onboarding, listings, reservation, Razorpay, pickup OTP.
- **Phase 2 (Weeks 5–6) — Marketplace:** PostGIS radius search, filters, notifications, admin verification panel.
- **Phase 3 (Weeks 7–10) — Intelligence:** XGBoost demand forecasting, dynamic pricing engine, waste alerts, ingredient batches.
- **Phase 4 (Weeks 11–16) — Expansion:** EcoSous B2B exchange, NGO donations, meal credits, multi-city readiness.

### Month-3 Target KPIs
- **50+** FSSAI-verified active sellers
- **200+** daily active food listings
- **100+** completed daily orders
- **50+ kg** food saved daily
- **> 4.2 / 5.0** average customer rating
- **< 10%** monthly seller churn
- **< 0.5%** mobile app crash rate
