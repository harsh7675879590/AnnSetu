# 🛠️ AnnSetu — Implementation Guide

> Step-by-step technical implementation plan for building the AnnSetu food redistribution platform.

---

## 📐 System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│  ┌──────────────────┐  ┌───────────────┐  ┌─────────────────┐  │
│  │  Customer App    │  │ Seller Web    │  │  Admin Panel    │  │
│  │ (React Native)   │  │ (Next.js)     │  │  (Next.js)      │  │
│  └────────┬─────────┘  └──────┬────────┘  └───────┬─────────┘  │
└───────────┼───────────────────┼───────────────────┼────────────┘
            │                   │                   │
            └───────────────────▼───────────────────┘
                         API Gateway (FastAPI)
            ┌──────────────────────────────────────────────┐
            │              BACKEND SERVICES                 │
            │  ┌──────────┐ ┌──────────┐ ┌─────────────┐  │
            │  │  Auth    │ │ Listings │ │   Orders    │  │
            │  │ Service  │ │ Service  │ │   Service   │  │
            │  └──────────┘ └──────────┘ └─────────────┘  │
            │  ┌──────────┐ ┌──────────┐ ┌─────────────┐  │
            │  │Payments  │ │  ML/AI   │ │  Exchange   │  │
            │  │ Service  │ │ Service  │ │   Service   │  │
            │  └──────────┘ └──────────┘ └─────────────┘  │
            └──────────────────────────────────────────────┘
            ┌──────────────────────────────────────────────┐
            │               DATA LAYER                      │
            │  PostgreSQL+PostGIS  │  Redis  │  S3 Storage  │
            └──────────────────────────────────────────────┘
```

---

## 📦 Phase 1 — Project Setup & Core Infrastructure (Week 1–2)

### 1.1 Repository Structure

```
AnnSetu/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI entry point
│   │   ├── config.py               # Settings (env vars)
│   │   ├── database.py             # DB connection
│   │   ├── models/                 # SQLAlchemy ORM models
│   │   │   ├── user.py
│   │   │   ├── seller.py
│   │   │   ├── food_listing.py
│   │   │   ├── order.py
│   │   │   ├── ingredient.py
│   │   │   └── prediction.py
│   │   ├── schemas/                # Pydantic schemas
│   │   │   ├── user.py
│   │   │   ├── listing.py
│   │   │   └── order.py
│   │   ├── routers/                # API route handlers
│   │   │   ├── auth.py
│   │   │   ├── listings.py
│   │   │   ├── orders.py
│   │   │   ├── sellers.py
│   │   │   ├── payments.py
│   │   │   └── ml.py
│   │   ├── services/               # Business logic
│   │   │   ├── auth_service.py
│   │   │   ├── listing_service.py
│   │   │   ├── order_service.py
│   │   │   ├── payment_service.py
│   │   │   └── notification_service.py
│   │   ├── ml/                     # ML models & inference
│   │   │   ├── demand_predictor.py
│   │   │   ├── waste_predictor.py
│   │   │   ├── pricing_engine.py
│   │   │   └── exchange_matcher.py
│   │   └── utils/
│   │       ├── otp.py
│   │       ├── geo.py
│   │       └── security.py
│   ├── alembic/                    # DB migrations
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── web/                        # Next.js (Seller + Admin)
│   │   ├── src/
│   │   │   ├── app/
│   │   │   ├── components/
│   │   │   └── lib/
│   │   ├── package.json
│   │   └── Dockerfile
│   └── mobile/                     # React Native (Customer)
│       ├── src/
│       │   ├── screens/
│       │   ├── components/
│       │   └── services/
│       └── package.json
├── database/
│   └── schema.sql
├── docker-compose.yml
└── README.md
```

### 1.2 Environment Setup

```bash
# Backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary \
            redis celery python-jose passlib[bcrypt] httpx \
            geoalchemy2 scikit-learn xgboost lightgbm openai \
            razorpay firebase-admin boto3 sentry-sdk

# Frontend (Web)
cd frontend/web
npx create-next-app@latest . --typescript --tailwind --app

# Mobile
cd frontend/mobile
npx create-expo-app . --template blank-typescript
```

### 1.3 Docker Compose

```yaml
# docker-compose.yml
version: "3.9"

services:
  db:
    image: postgis/postgis:15-3.3
    environment:
      POSTGRES_DB: annsetu
      POSTGRES_USER: annsetu_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    env_file: ./backend/.env
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app

  celery_worker:
    build: ./backend
    command: celery -A app.celery_app worker --loglevel=info
    env_file: ./backend/.env
    depends_on:
      - db
      - redis

  frontend_web:
    build: ./frontend/web
    ports:
      - "3000:3000"

volumes:
  pgdata:
```

---

## 🗄️ Phase 2 — Database Schema (Week 1)

```sql
-- database/schema.sql

-- Enable PostGIS for geospatial queries
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users (customers, sellers, admins)
CREATE TABLE users (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(15) UNIQUE NOT NULL,
    email       VARCHAR(255) UNIQUE,
    role        VARCHAR(20) NOT NULL CHECK (role IN ('customer', 'seller', 'admin', 'ngo')),
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Sellers (restaurants, cloud kitchens, grocery stores)
CREATE TABLE sellers (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    business_name   VARCHAR(200) NOT NULL,
    fssai_number    VARCHAR(50) UNIQUE NOT NULL,
    fssai_verified  BOOLEAN DEFAULT FALSE,
    address         TEXT NOT NULL,
    location        GEOMETRY(Point, 4326),   -- PostGIS geospatial point
    city            VARCHAR(100),
    pincode         VARCHAR(10),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_sellers_location ON sellers USING GIST(location);

-- Food Listings (discounted surplus meals)
CREATE TABLE food_listings (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id           UUID REFERENCES sellers(id) ON DELETE CASCADE,
    food_name           VARCHAR(200) NOT NULL,
    description         TEXT,
    quantity            INTEGER NOT NULL,
    quantity_remaining  INTEGER NOT NULL,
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

CREATE INDEX idx_listings_seller ON food_listings(seller_id);
CREATE INDEX idx_listings_status ON food_listings(status);
CREATE INDEX idx_listings_deadline ON food_listings(pickup_deadline);

-- Orders
CREATE TABLE orders (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id     UUID REFERENCES users(id),
    listing_id      UUID REFERENCES food_listings(id),
    quantity        INTEGER NOT NULL,
    total_amount    NUMERIC(10,2) NOT NULL,
    status          VARCHAR(30) DEFAULT 'pending'
                        CHECK (status IN ('pending','confirmed','ready','picked_up','cancelled')),
    pickup_code     VARCHAR(6),
    picked_up_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Payments
CREATE TABLE payments (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id            UUID REFERENCES orders(id),
    razorpay_order_id   VARCHAR(100),
    razorpay_payment_id VARCHAR(100),
    amount              NUMERIC(10,2) NOT NULL,
    status              VARCHAR(20) DEFAULT 'pending'
                            CHECK (status IN ('pending','paid','failed','refunded')),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Ingredients (for B2B exchange)
CREATE TABLE ingredients (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    ingredient_name VARCHAR(200) NOT NULL,
    quantity        NUMERIC(10,3) NOT NULL,
    unit            VARCHAR(20) NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Inventory Batches (tracks expiry)
CREATE TABLE inventory_batches (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ingredient_id       UUID REFERENCES ingredients(id),
    received_at         TIMESTAMPTZ NOT NULL,
    use_by              TIMESTAMPTZ NOT NULL,
    storage_conditions  TEXT,
    quantity            NUMERIC(10,3) NOT NULL
);

-- Sales History (for ML training)
CREATE TABLE sales_history (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id   UUID REFERENCES sellers(id),
    listing_id  UUID REFERENCES food_listings(id),
    quantity    INTEGER,
    sold_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ML Predictions
CREATE TABLE predictions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id           UUID REFERENCES sellers(id),
    predicted_demand    INTEGER,
    predicted_waste     NUMERIC(10,2),
    forecast_date       DATE NOT NULL,
    model_version       VARCHAR(50),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Donations
CREATE TABLE donations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    partner_id      UUID REFERENCES users(id),  -- NGO user
    listing_id      UUID REFERENCES food_listings(id),
    quantity        INTEGER,
    safety_status   VARCHAR(20) DEFAULT 'pending'
                        CHECK (safety_status IN ('pending','approved','rejected')),
    donated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Meal Credits (corporate-sponsored)
CREATE TABLE meal_credits (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sponsor_id              UUID REFERENCES users(id),
    beneficiary_reference   TEXT,
    amount                  NUMERIC(10,2),
    redemption_status       VARCHAR(20) DEFAULT 'unused'
                                CHECK (redemption_status IN ('unused','redeemed','expired')),
    expires_at              TIMESTAMPTZ,
    created_at              TIMESTAMPTZ DEFAULT NOW()
);

-- Waste Records (audit trail)
CREATE TABLE waste_records (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seller_id       UUID REFERENCES sellers(id),
    ingredient_id   UUID REFERENCES ingredients(id),
    listing_id      UUID REFERENCES food_listings(id),
    quantity        NUMERIC(10,3),
    reason          TEXT,
    recorded_at     TIMESTAMPTZ DEFAULT NOW()
);
```

---

## ⚙️ Phase 3 — Backend API (Weeks 2–4)

### 3.1 FastAPI Entry Point

```python
# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, listings, orders, sellers, payments, ml
from app.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AnnSetu API",
    description="Food redistribution platform API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,     prefix="/api/v1/auth",     tags=["Auth"])
app.include_router(sellers.router,  prefix="/api/v1/sellers",  tags=["Sellers"])
app.include_router(listings.router, prefix="/api/v1/listings", tags=["Listings"])
app.include_router(orders.router,   prefix="/api/v1/orders",   tags=["Orders"])
app.include_router(payments.router, prefix="/api/v1/payments", tags=["Payments"])
app.include_router(ml.router,       prefix="/api/v1/ml",       tags=["ML"])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "AnnSetu API"}
```

### 3.2 Database Connection

```python
# backend/app/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 3.3 Configuration

```python
# backend/app/config.py

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    RAZORPAY_KEY_ID: str
    RAZORPAY_KEY_SECRET: str

    FIREBASE_CREDENTIALS_PATH: str
    OPENAI_API_KEY: str

    AWS_ACCESS_KEY: str = ""
    AWS_SECRET_KEY: str = ""
    S3_BUCKET: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
```

### 3.4 Key API Endpoints

#### Auth Router
```python
# backend/app/routers/auth.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate, UserLogin, TokenResponse

router = APIRouter()

@router.post("/register", response_model=TokenResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    return AuthService(db).register(user_data)

@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    return AuthService(db).login(credentials)

@router.post("/send-otp")
def send_otp(phone: str, db: Session = Depends(get_db)):
    return AuthService(db).send_otp(phone)

@router.post("/verify-otp")
def verify_otp(phone: str, otp: str, db: Session = Depends(get_db)):
    return AuthService(db).verify_otp(phone, otp)
```

#### Listings Router
```python
# backend/app/routers/listings.py

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.listing_service import ListingService
from app.schemas.listing import ListingCreate, ListingResponse, NearbyListingsQuery

router = APIRouter()

@router.post("/", response_model=ListingResponse)
def create_listing(listing: ListingCreate, db: Session = Depends(get_db)):
    """Seller creates a new discounted food listing."""
    return ListingService(db).create(listing)

@router.get("/nearby", response_model=list[ListingResponse])
def get_nearby_listings(
    lat: float = Query(...),
    lng: float = Query(...),
    radius_km: float = Query(default=3.0),
    is_veg: Optional[bool] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Customer fetches active listings within radius using PostGIS."""
    return ListingService(db).get_nearby(lat, lng, radius_km, is_veg, max_price)

@router.get("/{listing_id}", response_model=ListingResponse)
def get_listing(listing_id: str, db: Session = Depends(get_db)):
    return ListingService(db).get_by_id(listing_id)

@router.patch("/{listing_id}")
def update_listing(listing_id: str, updates: dict, db: Session = Depends(get_db)):
    return ListingService(db).update(listing_id, updates)

@router.delete("/{listing_id}")
def cancel_listing(listing_id: str, db: Session = Depends(get_db)):
    return ListingService(db).cancel(listing_id)
```

#### Orders Router
```python
# backend/app/routers/orders.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.order_service import OrderService
from app.schemas.order import OrderCreate, OrderResponse

router = APIRouter()

@router.post("/", response_model=OrderResponse)
def place_order(order: OrderCreate, db: Session = Depends(get_db)):
    """Customer places an order. Reserves quantity and generates pickup OTP."""
    return OrderService(db).place(order)

@router.post("/{order_id}/confirm-pickup")
def confirm_pickup(order_id: str, otp: str, db: Session = Depends(get_db)):
    """Seller confirms pickup using OTP. Marks order as picked_up."""
    return OrderService(db).confirm_pickup(order_id, otp)

@router.get("/my-orders", response_model=list[OrderResponse])
def my_orders(customer_id: str, db: Session = Depends(get_db)):
    return OrderService(db).get_customer_orders(customer_id)

@router.get("/seller/{seller_id}", response_model=list[OrderResponse])
def seller_orders(seller_id: str, db: Session = Depends(get_db)):
    return OrderService(db).get_seller_orders(seller_id)
```

### 3.5 Geospatial Nearby Listings Query

```python
# backend/app/services/listing_service.py (key method)

from geoalchemy2.functions import ST_DWithin, ST_GeogFromText
from sqlalchemy import func

def get_nearby(self, lat: float, lng: float, radius_km: float, is_veg=None, max_price=None):
    point = f"POINT({lng} {lat})"
    radius_m = radius_km * 1000

    query = (
        self.db.query(FoodListing)
        .join(Seller, FoodListing.seller_id == Seller.id)
        .filter(
            FoodListing.status == "active",
            FoodListing.pickup_deadline > func.now(),
            FoodListing.quantity_remaining > 0,
            ST_DWithin(
                Seller.location.cast(Geography),
                func.ST_GeogFromText(point),
                radius_m
            )
        )
    )

    if is_veg is not None:
        query = query.filter(FoodListing.is_veg == is_veg)
    if max_price:
        query = query.filter(FoodListing.discounted_price <= max_price)

    return query.order_by(FoodListing.pickup_deadline.asc()).all()
```

---

## 🤖 Phase 4 — ML & AI Layer (Weeks 7–10)

### 4.1 Demand Prediction Model

```python
# backend/app/ml/demand_predictor.py

import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
from datetime import datetime

class DemandPredictor:
    """
    Predicts next-day demand for a seller based on:
    - Historical sales
    - Day of week / time of day
    - Weather (optional future feature)
    - Local events (optional)
    """

    def __init__(self, model_path: str = None):
        self.model = XGBRegressor(n_estimators=200, learning_rate=0.05)
        if model_path:
            self.model = joblib.load(model_path)

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df["day_of_week"] = pd.to_datetime(df["sold_at"]).dt.dayofweek
        df["hour"] = pd.to_datetime(df["sold_at"]).dt.hour
        df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)
        df["month"] = pd.to_datetime(df["sold_at"]).dt.month
        return df

    def train(self, sales_history: pd.DataFrame):
        df = self.prepare_features(sales_history)
        features = ["day_of_week", "hour", "is_weekend", "month"]
        X = df[features]
        y = df["quantity"]
        self.model.fit(X, y)

    def predict(self, seller_id: str, forecast_date: datetime) -> int:
        features = {
            "day_of_week": forecast_date.weekday(),
            "hour": 12,  # midday default
            "is_weekend": 1 if forecast_date.weekday() >= 5 else 0,
            "month": forecast_date.month
        }
        X = pd.DataFrame([features])
        prediction = int(self.model.predict(X)[0])
        return max(0, prediction)

    def save(self, path: str):
        joblib.dump(self.model, path)
```

### 4.2 Waste Prediction & Dynamic Pricing

```python
# backend/app/ml/pricing_engine.py

class DynamicPricingEngine:
    """
    Suggests optimal discount based on:
    - Time remaining before pickup deadline
    - Quantity remaining vs. original quantity
    - Historical sell-through rate
    - Demand prediction for the slot
    """

    def suggest_price(
        self,
        original_price: float,
        quantity_remaining: int,
        original_quantity: int,
        minutes_to_deadline: int,
        predicted_demand: int
    ) -> dict:
        fill_rate = quantity_remaining / max(original_quantity, 1)
        urgency = max(0, 1 - (minutes_to_deadline / 180))  # 3-hour window

        # Base discount: more time = less discount
        base_discount = 0.20  # 20% minimum
        urgency_discount = urgency * 0.30  # up to 30% extra when urgent
        surplus_discount = fill_rate * 0.15  # more leftovers = more discount

        total_discount = min(base_discount + urgency_discount + surplus_discount, 0.60)
        suggested_price = round(original_price * (1 - total_discount), 2)

        return {
            "suggested_price": suggested_price,
            "discount_percent": round(total_discount * 100, 1),
            "urgency_level": "high" if urgency > 0.7 else "medium" if urgency > 0.3 else "low"
        }
```

### 4.3 EcoSous B2B Ingredient Matcher

```python
# backend/app/ml/exchange_matcher.py

from typing import List, Dict
from dataclasses import dataclass
from math import radians, cos, sin, asin, sqrt

@dataclass
class IngredientOffer:
    seller_id: str
    ingredient: str
    quantity: float
    unit: str
    use_by_hours: float
    lat: float
    lng: float
    price_per_unit: float

def haversine_km(lat1, lng1, lat2, lng2) -> float:
    R = 6371
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlng/2)**2
    return 2 * R * asin(sqrt(a))

class ExchangeMatcher:
    """
    Matches surplus ingredient offers with buyers.
    Scoring = freshness * proximity * quantity_match
    """

    def find_matches(
        self,
        need: IngredientOffer,
        offers: List[IngredientOffer],
        max_distance_km: float = 5.0
    ) -> List[Dict]:
        matches = []
        for offer in offers:
            if offer.seller_id == need.seller_id:
                continue
            if offer.ingredient.lower() != need.ingredient.lower():
                continue
            if offer.quantity < need.quantity * 0.5:
                continue

            dist = haversine_km(need.lat, need.lng, offer.lat, offer.lng)
            if dist > max_distance_km:
                continue

            freshness_score = min(offer.use_by_hours / 48, 1.0)
            proximity_score = 1 - (dist / max_distance_km)
            qty_match_score = min(offer.quantity / need.quantity, 1.0)
            total_score = (freshness_score * 0.4 + proximity_score * 0.4 + qty_match_score * 0.2)

            matches.append({
                "offer": offer,
                "distance_km": round(dist, 2),
                "score": round(total_score, 3),
            })

        return sorted(matches, key=lambda x: x["score"], reverse=True)
```

---

## 💳 Phase 5 — Payments Integration (Week 4–5)

```python
# backend/app/services/payment_service.py

import razorpay
from app.config import settings

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

class PaymentService:

    def create_razorpay_order(self, amount_inr: float, order_id: str) -> dict:
        """Create a Razorpay order for the given INR amount."""
        razorpay_order = client.order.create({
            "amount": int(amount_inr * 100),  # paise
            "currency": "INR",
            "receipt": order_id,
            "payment_capture": 1
        })
        return razorpay_order

    def verify_payment(self, razorpay_order_id: str, razorpay_payment_id: str, signature: str) -> bool:
        """Verify Razorpay payment signature."""
        try:
            client.utility.verify_payment_signature({
                "razorpay_order_id": razorpay_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": signature
            })
            return True
        except Exception:
            return False

    def initiate_refund(self, payment_id: str, amount_inr: float) -> dict:
        return client.payment.refund(payment_id, {"amount": int(amount_inr * 100)})
```

---

## 🔔 Phase 6 — Notifications (Week 5)

```python
# backend/app/services/notification_service.py

import firebase_admin
from firebase_admin import credentials, messaging
from app.config import settings

cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
firebase_admin.initialize_app(cred)

class NotificationService:

    def send_to_device(self, fcm_token: str, title: str, body: str, data: dict = None):
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=data or {},
            token=fcm_token,
        )
        return messaging.send(message)

    def notify_order_confirmed(self, fcm_token: str, pickup_code: str, seller_name: str):
        self.send_to_device(
            fcm_token,
            title="Order Confirmed! 🎉",
            body=f"Your pickup code is {pickup_code}. Head to {seller_name}.",
            data={"type": "order_confirmed", "pickup_code": pickup_code}
        )

    def notify_listing_expiring(self, fcm_tokens: list, listing_name: str, minutes: int):
        """Notify nearby customers when a listing is about to expire."""
        for token in fcm_tokens:
            self.send_to_device(
                token,
                title=f"⏰ {listing_name} — {minutes} mins left!",
                body="Grab discounted food nearby before it's gone.",
                data={"type": "listing_expiring"}
            )

    def notify_seller_waste_alert(self, fcm_token: str, item: str):
        self.send_to_device(
            fcm_token,
            title="⚠️ Waste Alert",
            body=f"{item} is at risk of going to waste. List it now?",
            data={"type": "waste_alert"}
        )
```

---

## 📱 Phase 7 — Mobile App (Customer) Key Screens

### Screen Structure (React Native)
```
mobile/src/screens/
├── Auth/
│   ├── LoginScreen.tsx       # Phone number + OTP
│   └── OTPScreen.tsx
├── Home/
│   ├── HomeScreen.tsx        # Map + nearby listings
│   └── ListingCard.tsx
├── Listing/
│   ├── ListingDetailScreen.tsx
│   └── OrderConfirmScreen.tsx
├── Orders/
│   ├── MyOrdersScreen.tsx
│   └── PickupCodeScreen.tsx
└── Profile/
    └── ProfileScreen.tsx
```

### Key Nearby Listings Hook

```typescript
// mobile/src/hooks/useNearbyListings.ts

import { useState, useEffect } from 'react';
import * as Location from 'expo-location';
import { api } from '../services/api';

export function useNearbyListings(radiusKm = 3) {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [location, setLocation] = useState(null);

  useEffect(() => {
    (async () => {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') return;

      const loc = await Location.getCurrentPositionAsync({});
      setLocation(loc.coords);

      const data = await api.get('/listings/nearby', {
        params: {
          lat: loc.coords.latitude,
          lng: loc.coords.longitude,
          radius_km: radiusKm,
        }
      });
      setListings(data.data);
      setLoading(false);
    })();
  }, []);

  return { listings, loading, location };
}
```

---

## 🌐 Phase 8 — Seller Web Dashboard Key Pages

### Pages Structure (Next.js)
```
web/src/app/
├── (auth)/
│   └── login/page.tsx
├── dashboard/
│   ├── page.tsx              # Overview: today's orders, revenue, waste saved
│   ├── listings/
│   │   ├── page.tsx          # Active listings
│   │   └── new/page.tsx      # Create listing form
│   ├── orders/
│   │   └── page.tsx          # Incoming orders + OTP confirmation
│   ├── analytics/
│   │   └── page.tsx          # Demand charts, waste trends
│   └── inventory/
│       └── page.tsx          # Ingredient stock management
└── admin/
    ├── sellers/page.tsx       # Approve/reject FSSAI verification
    └── listings/page.tsx      # Platform-wide moderation
```

---

## 🧪 Testing Strategy

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing

# Key test files
tests/
├── test_auth.py
├── test_listings.py
├── test_orders.py
├── test_payments.py
├── test_geo.py          # Test PostGIS nearby queries
└── test_ml.py           # Test demand predictions
```

---

## 🚀 Deployment Checklist

### MVP Launch Requirements
- [ ] PostgreSQL + PostGIS setup and schema applied
- [ ] All environment variables configured
- [ ] FSSAI seller verification flow working
- [ ] Food listing creation + nearby search working
- [ ] Order placement + pickup OTP working
- [ ] Razorpay payment integration tested
- [ ] Firebase push notifications working
- [ ] Celery workers running (for async tasks)
- [ ] Sentry error monitoring enabled
- [ ] SSL certificates configured
- [ ] Rate limiting enabled on API
- [ ] Admin panel functional

### Production Environment Variables (`.env`)
```
DATABASE_URL=postgresql+psycopg2://user:pass@host/annsetu
REDIS_URL=redis://host:6379/0
SECRET_KEY=<your-256-bit-secret>
RAZORPAY_KEY_ID=rzp_live_...
RAZORPAY_KEY_SECRET=...
FIREBASE_CREDENTIALS_PATH=/app/firebase-credentials.json
OPENAI_API_KEY=sk-...
AWS_ACCESS_KEY=...
AWS_SECRET_KEY=...
S3_BUCKET=annsetu-media
SENTRY_DSN=https://...
```

---

## 📊 Key Metrics to Track

| Metric | Target (Month 3) |
|---|---|
| Active sellers onboarded | 50+ |
| Daily active listings | 200+ |
| Orders completed daily | 100+ |
| Food saved (kg/day) | 50+ kg |
| Avg. customer rating | > 4.2 / 5 |
| Seller churn rate | < 10% / month |
| App crash rate | < 0.5% |

---

*Implementation guide for AnnSetu — Anna (food) + Setu (bridge). Built to reduce food waste and make surplus meals accessible to everyone.*
