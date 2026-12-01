# AnnSetu — Debugging & Troubleshooting Playbook (`debugging.md`)

> Fast diagnostic commands, common failure modes across FastAPI, PostGIS, Redis, Celery, Razorpay, and Expo Mobile, and production triage steps.

---

## 1. Quick Health & Service Inspection

```bash
# Check container statuses and recent logs
docker compose ps
docker compose logs -f --tail=100 backend
docker compose logs -f --tail=100 celery_worker

# Verify API & Postgres PostGIS readiness
curl http://localhost:8000/health
docker compose exec db psql -U annsetu_user -d annsetu -c "SELECT PostGIS_Version();"
docker compose exec redis redis-cli ping
```

---

## 2. Common Issues & Fixes

### 2.1 PostGIS `/listings/nearby` Returns Empty or Wrong Distances
- **Symptom:** Known nearby sellers do not appear in search results.
- **Root Causes:**
  1. **Swapped Latitude / Longitude:** PostGIS `POINT(lng lat)` expects **longitude first, latitude second**. Check `ST_AsText(location)` in Postgres:
     ```sql
     SELECT id, business_name, ST_AsText(location) FROM sellers;
     ```
     In India, `lng` is ~`68–97` and `lat` is ~`8–37`. If `POINT(23.02 72.57)` appears, coordinates were inserted backwards.
  2. **Unverified FSSAI:** Query filters `sellers.fssai_verified = TRUE`.
  3. **Expired Deadline / Timezone Mismatch:** Ensure `pickup_deadline` is stored as timezone-aware UTC (`TIMESTAMPTZ`) and compared against `func.now()`.

### 2.2 Celery Worker Not Picking Up Tasks (Especially on Windows)
- **Symptom:** Tasks queue in Redis but never execute, or `ValueError: not enough values to unpack` on Windows.
- **Fix:** Always pass `--pool=solo` when running Celery locally on Windows:
  ```powershell
  celery -A app.celery_app worker --loglevel=info --pool=solo
  ```
- Inspect queued/active tasks:
  ```bash
  celery -A app.celery_app inspect active
  docker compose exec redis redis-cli LLEN celery
  ```

### 2.3 Razorpay Webhook Verification Failing (`400 Invalid Signature`)
- **Root Cause:** Reading and re-serializing JSON (`request.json()`) before verifying the HMAC signature alters whitespace/key order.
- **Fix:** Always verify `X-Razorpay-Signature` against the **raw request bytes** (`await request.body()`), using `RAZORPAY_WEBHOOK_SECRET` (not `RAZORPAY_KEY_SECRET`).

### 2.4 Alembic Autogenerate Tries to Drop `spatial_ref_sys`
- **Symptom:** `alembic revision --autogenerate` generates `op.drop_table('spatial_ref_sys')`.
- **Fix:** In `backend/alembic/env.py`, configure `include_object` to ignore PostGIS metadata tables (`spatial_ref_sys`, `geography_columns`, `geometry_columns`).

### 2.5 Expo Mobile App Cannot Reach `localhost:8000`
- **Symptom:** Network request failed on physical Android/iOS phone using Expo Go.
- **Root Cause:** `localhost` inside the phone points to the phone itself, not your dev laptop.
- **Fix:** Set `EXPO_PUBLIC_API_URL=http://<YOUR_LAN_IP>:8000/api/v1` and ensure Windows Firewall allows inbound TCP on port `8000`.

### 2.6 Stuck Reserved Stock (`quantity_remaining` Too Low)
- **Symptom:** Listings show `0 left` even though no confirmed orders exist.
- **Diagnosis:** Check `pending` orders older than 10 minutes (`SELECT * FROM orders WHERE status='pending' AND created_at < NOW() - INTERVAL '10 minutes';`). Ensure **Celery Beat** (`release_unpaid_reservations`) is running alongside the Celery worker.

---

## 3. Production Triage Workflow

1. **Check Sentry:** Locate stack trace, affected endpoint, and masked `user_id` / `request_id`.
2. **Check Prometheus / Metrics:** Look for spikes in `5xx` responses, DB connection pool exhaustion (`QueuePool limit overflow`), or PostGIS query duration `> 500ms`.
3. **Correlate Audit Logs:** Query `audit_logs` by `entity_id` for order/listing state history before issuing manual refunds or data fixes.
