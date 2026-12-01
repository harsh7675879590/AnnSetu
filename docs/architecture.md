# AnnSetu — System Architecture (`architecture.md`)

> Technical architecture, service boundaries, data flows, concurrency controls, and deployment topology for AnnSetu.

---

## 1. Architectural Philosophy

AnnSetu follows a **Modular Monolith** architecture for Phases 1–3, deliberately avoiding premature distributed complexity (no Kubernetes, Kafka, or microservices at launch).

- **Why Modular Monolith:** Single codebase with clean domain separation (`routers/` → `services/` → `models/`), ACID transactions across `food_listings`, `orders`, and `payments`, low latency, and simple Docker-based deployment.
- **Async Offloading:** Long-running or scheduled tasks (OTP SMS dispatch, FCM push alerts, listing expiration sweeps, ML batch training) run asynchronously via **Celery** backed by **Redis**.

---

## 2. High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                             CLIENT LAYER                                │
│  ┌────────────────────┐  ┌────────────────────┐  ┌───────────────────┐  │
│  │ Customer Mobile    │  │ Seller Dashboard   │  │ Admin Panel       │  │
│  │ React Native/Expo  │  │ Next.js (TS)       │  │ Next.js (TS)      │  │
│  └─────────┬──────────┘  └─────────┬──────────┘  └─────────┬─────────┘  │
└────────────┼───────────────────────┼───────────────────────┼────────────┘
             │ HTTPS / REST (JSON)   │                       │
             └───────────────────────▼───────────────────────┘
                        ┌─────────────────────────┐
                        │   Reverse Proxy / TLS   │
                        │    (Nginx / ALB)        │
                        └────────────┬────────────┘
                                     │
                        ┌────────────▼────────────┐
                        │   FastAPI Application   │
                        │  (Uvicorn / Gunicorn)   │
                        └────────────┬────────────┘
         ┌───────────────────────────┼───────────────────────────┐
         │                           │                           │
┌────────▼────────┐        ┌─────────▼─────────┐       ┌─────────▼─────────┐
│ Domain Services │        │   ML / AI Layer   │       │  External APIs    │
│ • Auth          │        │ • DemandPredictor │       │ • Razorpay        │
│ • Sellers       │        │ • DynamicPricing  │       │ • Firebase (FCM)  │
│ • Listings      │        │ • ExchangeMatcher │       │ • Google/Mappls   │
│ • Orders        │        │ • OpenAI / OCR    │       │ • S3 Storage      │
│ • Payments      │        └─────────┬─────────┘       │ • Sentry          │
└────────┬────────┘                  │                 └───────────────────┘
         │                           │
         ▼                           ▼
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│ PostgreSQL + PostGIS│    │       Redis         │    │   Celery Workers    │
│ • Relational Data   │◄───┤ • Cache / OTP TTL   │◄───┤ • Expiry Sweeper    │
│ • GIST Geo Indexes  │    │ • Rate Limit Store  │    │ • FCM Fan-out       │
│ • Audit Trails      │    │ • Celery Broker     │    │ • Nightly ML Train  │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
```

---

## 3. Core Component Responsibilities

| Component | Technology | Responsibility |
|---|---|---|
| **API Server** | Python 3.11+, FastAPI | Request validation (Pydantic), JWT auth, RBAC, REST routing, OpenAPI docs |
| **Geospatial Store** | PostgreSQL 15 + PostGIS 3.3 | Transactional persistence, `ST_DWithin` radius search, GIST indexing |
| **Cache & Broker** | Redis 7 | OTP storage with TTL, hot nearby-listing query caching, rate-limiting, Celery queue |
| **Async Workers** | Celery + Celery Beat | Expiring unpicked/deadline-passed listings, sending FCM push batches, ML retraining |
| **ML Inference** | XGBoost / LightGBM / Scikit-learn | Demand forecasting, waste risk scoring, dynamic pricing calculations |
| **Object Storage** | AWS S3 / S3-compatible | Dish images, FSSAI certificates, model `.joblib` artifacts |
| **Observability** | Sentry + Prometheus | Exception tracking, latency histograms, worker failure alerts |

---

## 4. Critical Data Flows

### 4.1 Atomic Order Reservation Flow (Preventing Overselling)
When two customers simultaneously reserve the last portion of a listing:
1. `OrderService.place()` starts a database transaction (`BEGIN`).
2. Executes `SELECT ... FROM food_listings WHERE id = :id FOR UPDATE` (pessimistic row lock).
3. Verifies `status == 'active'`, `pickup_deadline > NOW()`, and `quantity_remaining >= order.quantity`.
4. Decrements `quantity_remaining`; if `0`, sets `status = 'sold_out'`.
5. Creates `orders` row (`status = 'pending'`, 6-digit `pickup_code`) and `payments` row (`status = 'pending'`).
6. Commits transaction (`COMMIT`) and creates Razorpay order.
7. If payment fails or expires (10-minute unpaid reservation timeout via Celery task), quantity is atomically restored.

### 4.2 Geospatial Discovery Flow
1. Customer app sends `GET /api/v1/listings/nearby?lat=23.0225&lng=72.5714&radius_km=3`.
2. FastAPI checks Redis cache key quantized to geohash/rounded coordinates (short TTL `30s`) or queries PostGIS directly.
3. PostGIS uses `GIST` index on `sellers.location` via `ST_DWithin(location::geography, ST_MakePoint(lng, lat)::geography, radius_m)`.
4. Filters `status = 'active'`, `quantity_remaining > 0`, `pickup_deadline > NOW()`, and `sellers.fssai_verified = TRUE`.
5. Returns listings sorted by `pickup_deadline ASC` and distance.

### 4.3 Scheduled Background Jobs (Celery Beat)
| Job | Schedule | Action |
|---|---|---|
| `expire_stale_listings` | Every 1 min | Marks `food_listings` past `pickup_deadline` as `expired` |
| `release_unpaid_reservations` | Every 2 min | Cancels `pending` orders older than 10 mins and restores `quantity_remaining` |
| `notify_expiring_deals` | Every 15 min | Finds active listings expiring in 45–60 mins and pushes FCM alerts to nearby opted-in users |
| `retrain_demand_models` | Daily 02:00 IST | Aggregates `sales_history` and updates seller demand models & `predictions` table |

---

## 5. Scalability & Evolution Path

### Stage 1: Single Region Pilot (0–10k DAU)
- 1–2 containerized FastAPI instances behind Nginx/ALB.
- Managed PostgreSQL + PostGIS (Primary + automated daily snapshots).
- Single Redis instance + 1–2 Celery workers.

### Stage 2: Multi-City Growth (10k–100k DAU)
- Read replica for PostgreSQL (`GET /listings/nearby` routed to read replica).
- Redis Cluster / Sentinel for HA caching and broker.
- Dedicated ML inference worker container separated from transactional API pods.

### Stage 3: National Scale (100k+ DAU)
- City-level data partitioning / sharding on geospatial grids.
- Event streaming (Kafka/SQS) for real-time analytics and ONDC network adapter microservice.
