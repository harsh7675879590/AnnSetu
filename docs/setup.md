# AnnSetu — Local Development Setup (`setup.md`)

> Step-by-step instructions to run AnnSetu locally using Docker Compose or native toolchains on Windows, macOS, and Linux.

---

## 1. Prerequisites

| Tool | Minimum Version | Purpose |
|---|---|---|
| **Python** | `3.11+` | FastAPI backend & Celery workers |
| **Node.js** | `20 LTS` | Next.js web dashboard & React Native Expo CLI |
| **Docker & Docker Compose** | `24+` / `v2` | PostGIS, Redis, and containerized services |
| **Git** | `2.40+` | Version control |

---

## 2. Quick Start with Docker Compose (Recommended)

### Step 1: Clone & Enter Repository
```bash
git clone <repository-url> AnnSetu
cd AnnSetu
```

### Step 2: Configure Environment Variables
Create `backend/.env` from `backend/.env.example`:
```env
DATABASE_URL=postgresql+psycopg2://annsetu_user:annsetu_pass@db:5432/annsetu
REDIS_URL=redis://redis:6379/0
SECRET_KEY=replace_with_32_byte_random_hex
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Payments (Razorpay Test Mode)
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxx
RAZORPAY_WEBHOOK_SECRET=whsec_xxxxxxxxxxxx

# Notifications & AI (use mock/test values locally if unavailable)
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
OPENAI_API_KEY=sk-test-placeholder

# Object Storage
AWS_ACCESS_KEY=minioadmin
AWS_SECRET_KEY=minioadmin
S3_BUCKET=annsetu-local
```

### Step 3: Boot Services
```bash
docker compose up -d --build
```
Verify running containers:
- **PostgreSQL + PostGIS:** `localhost:5432`
- **Redis:** `localhost:6379`
- **FastAPI Backend:** `http://localhost:8000` (Swagger docs at `/docs`)
- **Next.js Seller/Admin Web:** `http://localhost:3000`

### Step 4: Verify Database & Health
```bash
curl http://localhost:8000/health
# Expected: {"status":"ok","service":"AnnSetu API"}
```

---

## 3. Native Local Setup (Without Docker for App Code)

If you prefer running `db` and `redis` in Docker while running Python/Node natively for faster hot-reload:

### 3.1 Start Only Data Stores
```bash
docker compose up -d db redis
```

### 3.2 Backend Setup (PowerShell / Bash)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1    # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

# Point DATABASE_URL & REDIS_URL to localhost in backend/.env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Start Celery worker in a second terminal:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
celery -A app.celery_app worker --loglevel=info --pool=solo  # --pool=solo required on Windows
```

### 3.3 Web Dashboard (Next.js)
```bash
cd frontend/web
npm install
cp .env.example .env.local   # NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm run dev
```

### 3.4 Customer Mobile App (Expo / React Native)
```bash
cd frontend/mobile
npm install
npx expo start
```
Scan the QR code with **Expo Go** on Android/iOS (ensure your phone and PC are on the same Wi-Fi and `EXPO_PUBLIC_API_URL` uses your machine's LAN IP rather than `localhost`).

---

## 4. Seeding Local Test Data

Run the seed script (when `backend/scripts/seed.py` is created) to populate sample Ahmedabad sellers, FSSAI numbers, and active food listings for immediate local testing:
```bash
python -m scripts.seed
```
