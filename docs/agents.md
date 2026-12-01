# AnnSetu — AI Agents & Engineering Agent Guidelines (`agents.md`)

> Specifications for both (A) **Runtime AI/ML Agents** powering AnnSetu's intelligence layer and (B) **Developer/Coding Agent Rules** when working inside this repository.

---

## Part A — Runtime AI & ML Agents in AnnSetu

### 1. Demand & Waste Prediction Pipeline
- **Implementation:** `backend/app/ml/demand_predictor.py` (`DemandPredictor` using `XGBRegressor` / `LightGBM`).
- **Inputs:** `sales_history` (`sold_at`, `quantity`), calendar features (`day_of_week`, `hour`, `is_weekend`, `month`), and seller category.
- **Trigger:** Nightly Celery Beat job (`02:00 IST`) writes next-day forecasts to the `predictions` table.
- **Guardrail:** Never activate automated waste alerts for a seller until at least **14 days** of real transaction history exist in `sales_history`.

### 2. Dynamic Pricing Engine
- **Implementation:** `backend/app/ml/pricing_engine.py` (`DynamicPricingEngine.suggest_price()`).
- **Logic:** Calculates recommended discount (`20%` base, capped at `60%` max) from three signals:
  - `urgency`: time remaining within a 180-minute pickup window.
  - `fill_rate`: `quantity_remaining / original_quantity`.
  - `predicted_demand`: historical sell-through expectation.
- **Guardrail:** Pricing engine is **advisory only**; sellers always approve or override the final `discounted_price`.

### 3. EcoSous B2B Ingredient Matcher Agent
- **Implementation:** `backend/app/ml/exchange_matcher.py` (`ExchangeMatcher`).
- **Scoring Function:**
  $$\text{Score} = 0.4 \cdot \text{Freshness} + 0.4 \cdot \text{Proximity} + 0.2 \cdot \text{QuantityMatch}$$
- **Constraints:**
  - Filters out self-matches (`offer.seller_id == need.seller_id`).
  - Maximum radius default: `5.0 km` (Haversine / PostGIS).
  - Minimum offer quantity: `>= 50%` of buyer need.
  - Requires valid `use_by` batch traceability in `inventory_batches`.

### 4. AI Seller Assistant & Vision/OCR Agent (Phase 3+)
- **LLM Provider:** OpenAI API (`OPENAI_API_KEY`).
- **Capabilities:**
  - Natural-language Q&A over seller profitability, top wasted items, and peak pickup windows.
  - Vision + OCR extraction from printed menus or ingredient invoice/expiry labels to pre-fill `food_listings` and `inventory_batches`.
- **Tool Access:** Connects to internal database read tools and pricing calculators via **MCP** (see [mcp-connection.md](./mcp-connection.md)).

---

## Part B — Coding & Repository Agent Instructions

When an AI coding agent (Antigravity, Codex, Cursor, Claude Code, etc.) edits or extends the AnnSetu codebase, it MUST obey these rules:

1. **Follow Modular Monolith Boundaries:**
   - Put HTTP parsing in `backend/app/routers/`.
   - Put business logic and DB transactions in `backend/app/services/`.
   - Put SQLAlchemy models in `backend/app/models/` and Pydantic validation in `backend/app/schemas/`.
   - Never put raw SQL queries or business logic directly inside FastAPI route handlers.
2. **Preserve Inventory Atomicity:**
   - Any code touching `food_listings.quantity_remaining` MUST use row-level locking (`with_for_update()`) inside a single DB transaction.
3. **Enforce FSSAI & Role Guards:**
   - Every seller-write endpoint must verify `seller.fssai_verified is True` before publishing a listing or accepting an order.
   - Never trust `customer_id` or `seller_id` from request body when an authenticated JWT `current_user` is available; always derive identity from the verified token.
4. **Geospatial Conventions:**
   - PostGIS stores coordinates as `POINT(longitude latitude)` (SRID `4326`), whereas REST query params accept `lat` and `lng` separately. Never swap `lat`/`lng` order in `ST_GeogFromText`.
5. **Respect "Do Not Build" Constraints:**
   - Do not introduce Kubernetes manifests, Kafka brokers, or courier delivery-tracking models unless explicitly requested for Phase 4+ expansion.
6. **Testing Requirement:**
   - Every new service method or endpoint must ship with `pytest` coverage in `backend/tests/`.
