-- AnnSetu Core PostgreSQL + PostGIS Schema
-- Initialized automatically by docker-compose.yml on fresh database creation.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS users (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(15) UNIQUE NOT NULL,
    email       VARCHAR(255) UNIQUE,
    role        VARCHAR(20) NOT NULL CHECK (role IN ('customer', 'seller', 'admin', 'ngo')),
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sellers (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    business_name   VARCHAR(200) NOT NULL,
    fssai_number    VARCHAR(50) UNIQUE NOT NULL,
    fssai_verified  BOOLEAN DEFAULT FALSE,
    address         TEXT NOT NULL,
    location        GEOMETRY(Point, 4326),
    city            VARCHAR(100),
    pincode         VARCHAR(10),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sellers_location ON sellers USING GIST(location);

CREATE TABLE IF NOT EXISTS food_listings (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id           UUID REFERENCES sellers(id) ON DELETE CASCADE,
    food_name           VARCHAR(200) NOT NULL,
    description         TEXT,
    quantity            INTEGER NOT NULL CHECK (quantity > 0),
    quantity_remaining  INTEGER NOT NULL CHECK (quantity_remaining >= 0),
    original_price      NUMERIC(10,2) NOT NULL,
    discounted_price    NUMERIC(10,2) NOT NULL,
    pickup_deadline     TIMESTAMPTZ NOT NULL,
    is_veg              BOOLEAN DEFAULT TRUE,
    allergen_info       TEXT,
    image_url           TEXT,
    status              VARCHAR(20) DEFAULT 'active'
                            CHECK (status IN ('active', 'sold_out', 'expired', 'cancelled')),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_listings_seller ON food_listings(seller_id);
CREATE INDEX IF NOT EXISTS idx_listings_active_feed
    ON food_listings(pickup_deadline, discounted_price)
    WHERE status = 'active' AND quantity_remaining > 0;

CREATE TABLE IF NOT EXISTS orders (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id     UUID REFERENCES users(id),
    listing_id      UUID REFERENCES food_listings(id),
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    total_amount    NUMERIC(10,2) NOT NULL,
    status          VARCHAR(30) DEFAULT 'pending'
                        CHECK (status IN ('pending','confirmed','ready','picked_up','cancelled')),
    pickup_code     VARCHAR(6),
    picked_up_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id, created_at DESC);

CREATE TABLE IF NOT EXISTS payments (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id            UUID REFERENCES orders(id),
    razorpay_order_id   VARCHAR(100),
    razorpay_payment_id VARCHAR(100),
    amount              NUMERIC(10,2) NOT NULL,
    status              VARCHAR(20) DEFAULT 'pending'
                            CHECK (status IN ('pending','paid','failed','refunded')),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS pickup_records (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id            UUID REFERENCES orders(id),
    pickup_code         VARCHAR(6) NOT NULL,
    collected_at        TIMESTAMPTZ DEFAULT NOW(),
    verified_by_user_id UUID REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS ingredients (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    ingredient_name VARCHAR(200) NOT NULL,
    quantity        NUMERIC(10,3) NOT NULL,
    unit            VARCHAR(20) NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inventory_batches (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ingredient_id       UUID REFERENCES ingredients(id),
    received_at         TIMESTAMPTZ NOT NULL,
    use_by              TIMESTAMPTZ NOT NULL,
    storage_conditions  TEXT,
    quantity            NUMERIC(10,3) NOT NULL
);

CREATE TABLE IF NOT EXISTS sales_history (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id   UUID REFERENCES sellers(id),
    listing_id  UUID REFERENCES food_listings(id),
    quantity    INTEGER NOT NULL,
    sold_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sales_history_seller_time ON sales_history(seller_id, sold_at DESC);

CREATE TABLE IF NOT EXISTS predictions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id           UUID REFERENCES sellers(id),
    predicted_demand    INTEGER,
    predicted_waste     NUMERIC(10,2),
    forecast_date       DATE NOT NULL,
    model_version       VARCHAR(50),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS donations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    partner_id      UUID REFERENCES users(id),
    listing_id      UUID REFERENCES food_listings(id),
    quantity        INTEGER,
    safety_status   VARCHAR(20) DEFAULT 'pending'
                        CHECK (safety_status IN ('pending','approved','rejected')),
    donated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS meal_credits (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sponsor_id              UUID REFERENCES users(id),
    beneficiary_reference   TEXT,
    amount                  NUMERIC(10,2),
    redemption_status       VARCHAR(20) DEFAULT 'unused'
                                CHECK (redemption_status IN ('unused','redeemed','expired')),
    expires_at              TIMESTAMPTZ,
    created_at              TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS waste_records (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    ingredient_id   UUID REFERENCES ingredients(id),
    listing_id      UUID REFERENCES food_listings(id),
    quantity        NUMERIC(10,3),
    reason          TEXT,
    recorded_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(50) NOT NULL,
    entity_id   UUID NOT NULL,
    action      VARCHAR(50) NOT NULL,
    actor_id    UUID REFERENCES users(id),
    old_values  JSONB,
    new_values  JSONB,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
