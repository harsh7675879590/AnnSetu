# 🌾 AnnSetu

> **Anna (food) + Setu (bridge)** — An Indian-rooted platform bridging surplus food and people.

AnnSetu is a **hyperlocal food redistribution and affordable food marketplace** that reduces food waste while making nutritious meals accessible and affordable. It connects restaurants, cloud kitchens, and grocery stores that have surplus food with nearby customers, NGOs, and community kitchens — in real time.

---

## 🧩 The Problem

India wastes **~68.8 million tonnes of food annually** while millions remain food-insecure. The core issues:

- Restaurants and cloud kitchens overproduce and discard safe, unsold food daily.
- Food is wasted at three stages: **over-purchasing → overproduction → unsold meals**.
- There is no structured, dignified, tech-enabled marketplace to redistribute this surplus.
- Existing donation models lack traceability, real-time matching, and commercial viability.

---

## 💡 The Solution — AnnSetu

AnnSetu creates value at **three distinct stages**:

| Stage | Action |
|---|---|
| Before cooking | Reduce over-purchasing and overproduction via AI demand forecasting |
| After cooking | Sell safe unsold meals at discounted prices to nearby customers |
| Across businesses | Redistribute eligible surplus ingredients via B2B exchange (EcoSous) |

---

## 🚀 Key Features

### 👥 Three Interfaces, One Ecosystem

#### 📱 Customer App
- Discover nearby affordable surplus meals on a map
- Budget-based food search and filtering
- Food safety details and seller ratings
- Order reservation with real-time slot countdown
- Payment (online or pay-at-pickup)
- Pickup OTP verification

#### 🏪 Seller Dashboard (Web + Mobile)
- Create and manage discounted food listings
- Set pickup windows and quantities
- Real-time order tracking
- AI-powered demand and waste prediction
- Profitability analytics dashboard
- Ingredient inventory management

#### 🛠️ Admin Panel
- Seller onboarding and FSSAI verification
- Platform-wide listing moderation
- Donation partner management
- Analytics and reporting

---

### 🔁 EcoSous Food Exchange (B2B Ingredient Exchange)
A hyperlocal B2B marketplace for surplus *ingredients* (not just cooked food):

- Restaurant A has 8 kg of unused potatoes → Restaurant B needs 6 kg
- AI matches based on: quantity, location, quality, remaining shelf life, price, transport cost
- Enables a true **circular food economy**

---

### 🤖 AI & Intelligence Layer
- **Demand prediction** — forecasts daily order volume per seller
- **Waste prediction** — alerts sellers before surplus becomes waste
- **Dynamic pricing recommendations** — suggest optimal discount levels
- **AI seller assistant** — answers seller questions, suggests actions
- **Computer vision + OCR** — menu scanning and food label reading

---

## 💰 Business Model

| Revenue Stream | How It Works |
|---|---|
| Transaction commission | Small % on completed discounted food orders |
| Seller subscription | Advanced demand forecasting and analytics access |
| B2B exchange fee | Fee on successful ingredient transactions |
| Sponsored meal credits | Corporate-funded community meals for beneficiaries |
| Enterprise analytics | Waste and inventory analytics for restaurant chains |

---

## 🗺️ Launch Strategy

### Recommended Pilot: Ahmedabad, Gujarat
Start with one city, one neighbourhood, a small group of sellers and a working transaction flow.

### Phase-wise Execution

| Phase | Timeline | Focus |
|---|---|---|
| Phase 1 — Validation | Weeks 1–4 | Seller onboarding, food listing, pickup OTP, payment |
| Phase 2 — Marketplace | Weeks 5–6 | Location-based discovery, order reservation, admin dashboard |
| Phase 3 — Intelligence | Weeks 7–10 | Demand/waste prediction, dynamic pricing, ingredient inventory |
| Phase 4 — Expansion | Weeks 11–16 | Ingredient exchange, NGO integration, meal credits, multi-city |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js, TypeScript, Tailwind CSS |
| **Mobile** | React Native / Expo |
| **Backend** | Python, FastAPI |
| **Database** | PostgreSQL + PostGIS |
| **Cache** | Redis |
| **Background jobs** | Celery |
| **ML / AI** | Scikit-learn, XGBoost, LightGBM |
| **LLM** | OpenAI API |
| **Computer Vision** | Vision model + OCR |
| **Route Optimization** | Google OR-Tools |
| **Payments** | Razorpay |
| **Maps** | Google Maps / Mappls |
| **Notifications** | Firebase Cloud Messaging |
| **Storage** | S3-compatible object storage |
| **Deployment** | Docker, AWS / Azure |
| **Monitoring** | Sentry + Prometheus |

> **Note:** Avoid Kubernetes, Kafka, and microservices at launch. Keep it simple until traffic justifies complexity.

---

## 🗄️ Database Schema (Core Tables)

| Table | Key Fields |
|---|---|
| `users` | id, name, phone, role |
| `sellers` | id, user_id, business_name, FSSAI_details, location |
| `food_listings` | id, seller_id, food_name, quantity, original_price, discounted_price, pickup_deadline |
| `ingredients` | id, seller_id, ingredient_name, quantity, unit |
| `inventory_batches` | id, ingredient_id, received_at, use_by, storage_conditions |
| `sales_history` | id, seller_id, product_id, quantity, sold_at |
| `predictions` | id, seller_id, predicted_demand, predicted_waste, forecast_date |
| `orders` | id, customer_id, listing_id, quantity, total_amount, status |
| `payments` | id, order_id, payment_reference, status |
| `pickup_records` | id, order_id, pickup_code, collected_at |
| `donations` | id, seller_id, partner_id, quantity, safety_status |
| `meal_credits` | id, sponsor_id, beneficiary_reference, amount, redemption_status |
| `waste_records` | id, seller_id, ingredient_id, quantity, reason |

Use **PostgreSQL + PostGIS** for location queries. Maintain audit trails for stock changes, listings, pricing, and orders.

---

## ⚖️ Regulatory Compliance (India)

AnnSetu is built compliance-first:

- **FSSAI Surplus Food Regulations 2019** — Governs food donations, safe handling, storage, and labeling
- **ONDC integration** — Open Network for Digital Commerce compatibility
- Seller FSSAI license verification at onboarding
- Distinction between **commercial discounted sales** vs. **free food donations** (different regulatory paths)
- Traceability audit log for all food movements

---

## 🚫 What We WON'T Do (by design)

1. **No AI everywhere from day one** — Get the marketplace working first. Without real data, predictions are guesswork.
2. **No delivery infrastructure initially** — Pickup-only is simpler, cheaper, and faster to validate.
3. **Never market it as "food for the poor"** — Position as affordable, smart, and sustainable food discovery. Dignified for everyone.

---

## 🌍 Long-term Vision

AnnSetu is designed to grow beyond food redistribution. The name and mission should eventually represent:

- **Food intelligence** — predicting and preventing waste at scale
- **Supply-chain optimization** — from farm to fork
- **Affordable nutrition** — democratizing access to good food
- **A global circular food economy** — where nothing valuable goes to waste

---

## 📁 Project Structure

```
AnnSetu/
├── README.md
├── IMPLEMENTATION.md
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── routers/
│   │   ├── services/
│   │   └── ml/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── web/          (Next.js seller dashboard + admin)
│   └── mobile/       (React Native customer app)
├── database/
│   └── schema.sql
└── docker-compose.yml
```

---

## 🤝 Contributing

This project is in early ideation and MVP stage. Contributions welcome in:
- Backend API (Python/FastAPI)
- Mobile app (React Native)
- ML demand prediction models
- UI/UX design

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built with ❤️ to bridge the gap between food surplus and food need — across India.*
