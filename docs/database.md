# AnnSetu — Database Design & Schema (`database.md`)

> PostgreSQL 15 + PostGIS 3.3 schema specification, Entity-Relationship model, indexing strategy, audit requirements, and migration conventions.

---

## 1. Database Engine & Extensions

- **Engine:** PostgreSQL 15+
- **Required Extensions:**
  - `postgis` — Geospatial types (`GEOMETRY(Point, 4326)`, `GEOGRAPHY`) and `ST_DWithin` proximity queries.
  - `uuid-ossp` — UUID v4 primary keys across all tables to prevent ID enumeration.

---

## 2. Entity-Relationship Overview

```
users (1) ────────── (0..1) sellers
  │                     │
  │ (customer)          ├── (N) food_listings ── (N) orders ── (1) payments
  │                     │                             └── (0..1) pickup_records
  │                     ├── (N) ingredients ── (N) inventory_batches
  │                     ├── (N) sales_history
  │                     ├── (N) predictions
  │                     ├── (N) donations ◄── (ngo user)
  │                     └── (N) waste_records
  │
  └── (sponsor) ──────── (N) meal_credits
```

---

## 3. Core Tables Reference

### 3.1 `users`
Stores all platform actors (`customer`, `seller`, `admin`, `ngo`).
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `UUID` | `PK`, default `uuid_generate_v4()` | |
| `name` | `VARCHAR(100)` | `NOT NULL` | |
| `phone` | `VARCHAR(15)` | `UNIQUE NOT NULL` | E.164 format (`+91...`) |
| `email` | `VARCHAR(255)` | `UNIQUE` | Optional for customers; required for sellers/admins |
| `role` | `VARCHAR(20)` | `CHECK IN ('customer','seller','admin','ngo')` | |
| `is_active` | `BOOLEAN` | Default `TRUE` | Soft-disable account |
| `created_at` | `TIMESTAMPTZ` | Default `NOW()` | |
| `updated_at` | `TIMESTAMPTZ` | Default `NOW()` | |

### 3.2 `sellers`
Stores business profile, FSSAI compliance status, and geospatial coordinates.
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `UUID` | `PK` | |
| `user_id` | `UUID` | `FK -> users.id ON DELETE CASCADE` | |
| `business_name` | `VARCHAR(200)` | `NOT NULL` | |
| `fssai_number` | `VARCHAR(50)` | `UNIQUE NOT NULL` | 14-digit FSSAI license |
| `fssai_verified` | `BOOLEAN` | Default `FALSE` | Must be `TRUE` to publish listings |
| `address` | `TEXT` | `NOT NULL` | |
| `location` | `GEOMETRY(Point, 4326)` | | `(longitude, latitude)` WGS84 |
| `city` | `VARCHAR(100)` | | e.g., `Ahmedabad` |
| `pincode` | `VARCHAR(10)` | | |
| `is_active` | `BOOLEAN` | Default `TRUE` | |
| `created_at` | `TIMESTAMPTZ` | Default `NOW()` | |

### 3.3 `food_listings`
Discounted surplus cooked meals or bakery/grocery bundles.
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `UUID` | `PK` | |
| `seller_id` | `UUID` | `FK -> sellers.id ON DELETE CASCADE` | |
| `food_name` | `VARCHAR(200)` | `NOT NULL` | |
| `description` | `TEXT` | | Portion size, contents |
| `quantity` | `INTEGER` | `NOT NULL` | Initial portions listed |
| `quantity_remaining` | `INTEGER` | `NOT NULL` | Atomically decremented on order |
| `original_price` | `NUMERIC(10,2)` | `NOT NULL` | |
| `discounted_price` | `NUMERIC(10,2)` | `NOT NULL` | Must be `< original_price` |
| `pickup_deadline` | `TIMESTAMPTZ` | `NOT NULL` | UTC timestamp |
| `is_veg` | `BOOLEAN` | Default `TRUE` | |
| `allergen_info` | `TEXT` | | Dairy, nuts, gluten, etc. |
| `image_url` | `TEXT` | | S3 URL |
| `status` | `VARCHAR(20)` | `CHECK IN ('active','sold_out','expired','cancelled')` | |
| `created_at` | `TIMESTAMPTZ` | Default `NOW()` | |

### 3.4 `orders`, `payments`, and `pickup_records`
- **`orders`:** `id`, `customer_id` (`FK -> users.id`), `listing_id` (`FK -> food_listings.id`), `quantity`, `total_amount`, `status` (`pending`, `confirmed`, `ready`, `picked_up`, `cancelled`), `pickup_code` (`VARCHAR(6)`), `picked_up_at`, `created_at`.
- **`payments`:** `id`, `order_id` (`FK -> orders.id`), `razorpay_order_id`, `razorpay_payment_id`, `amount`, `status` (`pending`, `paid`, `failed`, `refunded`), `created_at`.
- **`pickup_records`:** Dedicated pickup verification log (`id`, `order_id`, `pickup_code`, `collected_at`, `verified_by_user_id`) for dispute resolution and FSSAI traceability.

### 3.5 Inventory, ML & Circular Economy Tables
- **`ingredients`:** `id`, `seller_id`, `ingredient_name`, `quantity` (`NUMERIC(10,3)`), `unit` (`kg`, `L`, `pcs`), `created_at`.
- **`inventory_batches`:** `id`, `ingredient_id`, `received_at`, `use_by`, `storage_conditions`, `quantity`.
- **`sales_history`:** `id`, `seller_id`, `listing_id`, `quantity`, `sold_at` (append-only historical feed for XGBoost/LightGBM).
- **`predictions`:** `id`, `seller_id`, `predicted_demand`, `predicted_waste`, `forecast_date`, `model_version`, `created_at`.
- **`donations`:** `id`, `seller_id`, `partner_id` (`FK -> users.id` NGO), `listing_id`, `quantity`, `safety_status` (`pending`, `approved`, `rejected`), `donated_at`.
- **`meal_credits`:** `id`, `sponsor_id` (`FK -> users.id`), `beneficiary_reference`, `amount`, `redemption_status` (`unused`, `redeemed`, `expired`), `expires_at`, `created_at`.
- **`waste_records`:** `id`, `seller_id`, `ingredient_id`, `listing_id`, `quantity`, `reason`, `recorded_at`.

---

## 4. Indexing Strategy

```sql
-- Spatial GIST index for fast radius search
CREATE INDEX idx_sellers_location ON sellers USING GIST(location);

-- Composite partial index for active marketplace feed
CREATE INDEX idx_listings_active_feed
    ON food_listings(pickup_deadline, discounted_price)
    WHERE status = 'active' AND quantity_remaining > 0;

CREATE INDEX idx_listings_seller ON food_listings(seller_id);
CREATE INDEX idx_orders_customer ON orders(customer_id, created_at DESC);
CREATE INDEX idx_sales_history_seller_time ON sales_history(seller_id, sold_at DESC);
```

---

## 5. Audit Trail & Compliance Design

Per FSSAI Surplus Food Regulations and financial compliance, maintain an `audit_logs` table (or append-only event log) capturing:
- Stock adjustments (`ingredients`, `inventory_batches`)
- Listing creation, price changes, and cancellations (`food_listings`)
- Order state transitions and pickup OTP validations (`orders`)
- FSSAI verification approvals/rejections (`sellers`)

Fields: `id`, `entity_type`, `entity_id`, `action`, `actor_id`, `old_values (JSONB)`, `new_values (JSONB)`, `created_at`.

---

## 6. Migrations with Alembic

- Never modify `database/schema.sql` alone in production environments once live; generate versioned Alembic migrations in `backend/alembic/versions/`.
- **Commands:**
  ```bash
  alembic revision --autogenerate -m "add audit_logs table"
  alembic upgrade head
  ```
- Note on PostGIS with Alembic: ensure `geoalchemy2` is imported in `env.py` and exclude PostGIS system tables (`spatial_ref_sys`) in `include_object` filter.
