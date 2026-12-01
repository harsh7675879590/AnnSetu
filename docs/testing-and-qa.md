# AnnSetu — Testing & Quality Assurance (`testing-and-qa.md`)

> Automated test pyramid, PostGIS & concurrency test cases, ML validation, and manual QA checklists before release.

---

## 1. Testing Pyramid & Tooling

| Layer | Framework | Target Coverage | Scope |
|---|---|---|---|
| **Unit Tests** | `pytest` / `unittest.mock` | `> 85%` on `services/` & `ml/` | Pricing rules, `ExchangeMatcher`, OTP validation, Pydantic schemas |
| **Integration Tests** | `pytest` + `TestClient` + PostGIS test DB | All API routers | Auth, RBAC, atomic `orders` reservation, `ST_DWithin` radius search |
| **Frontend Tests** | Jest + React Testing Library | Key UI components | Form validation, OTP entry, listing cards |
| **E2E / Pilot Smoke** | Playwright (Web) / Detox or Maestro (Mobile) | Critical user journeys | Seller lists meal → Customer reserves & pays → Seller confirms OTP |
| **Load Testing** | Locust / k6 | Peak dinner rush | Concurrent `/listings/nearby` reads & competing `/orders/` writes |

---

## 2. Backend Test Suite Structure (`backend/tests/`)

```
backend/tests/
├── conftest.py          # Ephemeral PostGIS test DB & FastAPI TestClient fixtures
├── test_auth.py         # OTP generation, TTL expiry, JWT issuance & role guards
├── test_listings.py     # FSSAI verification gate, listing creation, expiry status
├── test_geo.py          # PostGIS ST_DWithin accuracy (1km vs 3km vs 10km)
├── test_orders.py       # Atomic concurrency test (preventing oversell), pickup OTP
├── test_payments.py     # Mocked Razorpay signature verification & webhook idempotency
└── test_ml.py           # DemandPredictor, DynamicPricingEngine, ExchangeMatcher
```

### Running Tests Locally
```bash
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## 3. Critical Test Scenarios (Must Never Regress)

1. **Concurrent Last-Item Race Condition (`test_orders.py`):**
   - Setup: Listing with `quantity_remaining = 1`.
   - Action: Fire 5 parallel `POST /api/v1/orders/` requests via `ThreadPoolExecutor` / `asyncio.gather`.
   - Expected: Exactly `1` succeeds (`201`), `4` fail cleanly (`409` / `400`), and `quantity_remaining == 0` (never negative).
2. **Unverified Seller Blocking (`test_listings.py`):**
   - Seller with `fssai_verified = False` attempts `POST /api/v1/listings/`.
   - Expected: `403 Forbidden`.
3. **PostGIS Coordinate Ordering (`test_geo.py`):**
   - Seller at Ahmedabad (`lat=23.0225, lng=72.5714`), customer `2.1 km` away.
   - Query `radius_km=3.0` returns listing; `radius_km=1.5` excludes it.
4. **Dynamic Pricing Bounds (`test_ml.py`):**
   - Discount never drops below `20%` and never exceeds `60%` regardless of extreme `minutes_to_deadline` values.

---

## 4. Pre-Release QA Checklist

### Functional QA
- [ ] Seller onboarding rejects invalid/empty FSSAI numbers.
- [ ] Expired listings (`pickup_deadline < NOW()`) disappear from `/listings/nearby`.
- [ ] Unpaid `pending` orders release reserved stock after timeout.
- [ ] Wrong pickup OTP fails and locks after 5 attempts; valid OTP transitions order to `picked_up`.
- [ ] Razorpay payment failure triggers stock restoration; seller cancellation triggers refund.

### Non-Functional QA
- [ ] `/listings/nearby` responds in `< 200ms` p95 with 1,000+ seeded listings.
- [ ] Mobile app handles denied GPS permission gracefully with manual area/pincode fallback.
- [ ] All error payloads hide stack traces in production (`DEBUG=False`) and report to Sentry.
