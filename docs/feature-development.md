# AnnSetu — Feature Development Guide (`feature-development.md`)

> Standard engineering workflow, module scaffolding patterns, Git conventions, and definition-of-done for adding features to AnnSetu.

---

## 1. Git Branching & Commit Conventions

- **Main branches:**
  - `main` — Production-ready code.
  - `develop` — Integration branch for active sprint features.
- **Feature branches:** `feat/<scope>-<short-name>` (e.g., `feat/orders-pickup-otp`, `feat/ml-dynamic-pricing`).
- **Bugfix branches:** `fix/<scope>-<short-name>`.
- **Commit messages (Conventional Commits):**
  - `feat(listings): add allergen filtering to nearby endpoint`
  - `fix(orders): prevent race condition on concurrent last-item reserve`
  - `docs(api): document meal credits endpoints`

---

## 2. How to Add a New Backend Feature

Every backend feature must cleanly cross the 4 layers of AnnSetu's modular monolith:

```
1. Model (SQLAlchemy)   ──► backend/app/models/<domain>.py
2. Schema (Pydantic v2) ──► backend/app/schemas/<domain>.py
3. Service (Logic/DB)   ──► backend/app/services/<domain>_service.py
4. Router (FastAPI)     ──► backend/app/routers/<domain>.py  (mounted in main.py)
5. Migration (Alembic)  ──► backend/alembic/versions/
6. Tests (Pytest)       ──► backend/tests/test_<domain>.py
```

### Checklist When Implementing a Feature
1. **Schema Change?** Add SQLAlchemy model fields + generate Alembic migration (`alembic revision --autogenerate`).
2. **Validation?** Define strict Pydantic request/response schemas (e.g., `discounted_price < original_price`, `quantity > 0`, `pickup_deadline > now()`).
3. **Auth & RBAC?** Inject `current_user = Depends(require_role("seller"))` (or appropriate role) in the router.
4. **Audit Trail?** Record state-changing mutations (stock updates, price changes, FSSAI decisions) in `audit_logs`.
5. **Async Side Effects?** Dispatch push notifications or email/SMS alerts via Celery `.delay(...)` rather than blocking the HTTP response.
6. **Tests?** Write happy-path, validation-failure, and permission-denied tests.

---

## 3. Frontend Feature Pattern

### 3.1 Next.js Seller & Admin Web (`frontend/web`)
- Use Server Components by default; add `'use client'` only for interactive forms, tables, and real-time order polling.
- Centralize API calls in `src/lib/api.ts` with automatic JWT attachment and `401` redirect handling.
- Keep domain UI organized by route (`src/app/dashboard/...`, `src/app/admin/...`) and reusable widgets in `src/components/`.

### 3.2 React Native Mobile (`frontend/mobile`)
- Encapsulate API & location hooks in `src/hooks/` (e.g., `useNearbyListings.ts`).
- Cache active order & pickup OTP locally (AsyncStorage / SecureStore) so customers can display their `pickup_code` even with flaky mobile data inside a restaurant.

---

## 4. Pull Request Definition of Done (DoD)

- [ ] Code adheres to `ruff` / `black` (Python) and `eslint` / `tsc --noEmit` (TypeScript).
- [ ] All unit and integration tests pass (`pytest` and frontend checks).
- [ ] New environment variables (if any) added to `.env.example` and `docs/setup.md`.
- [ ] API changes reflected in `docs/api.md`.
- [ ] No hardcoded secrets, API keys, or PII logged to stdout.
