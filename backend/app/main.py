"""FastAPI application entry point for AnnSetu."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.modules.ai_engine.router import router as ai_router
from app.modules.analytics.router import router as analytics_router
from app.modules.auth.router import router as auth_router
from app.modules.donations.router import router as donations_router
from app.modules.exchange.router import router as exchange_router
from app.modules.inventory.router import router as inventory_router
from app.modules.marketplace.router import router as marketplace_router
from app.modules.orders.router import router as orders_router
from app.modules.payments.router import router as payments_router
from app.modules.sellers.router import router as sellers_router
from app.modules.users.router import router as users_router

app = FastAPI(
    title="AnnSetu API",
    description="Hyperlocal food redistribution, food intelligence, and EcoSous B2B exchange API",
    version="0.1.0",
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.ENVIRONMENT == "development" else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(auth_router, prefix=f"{API_PREFIX}/auth", tags=["Auth"])
app.include_router(users_router, prefix=f"{API_PREFIX}/users", tags=["Users"])
app.include_router(sellers_router, prefix=f"{API_PREFIX}/sellers", tags=["Sellers"])
app.include_router(marketplace_router, prefix=f"{API_PREFIX}/listings", tags=["Marketplace"])
app.include_router(orders_router, prefix=f"{API_PREFIX}/orders", tags=["Orders"])
app.include_router(payments_router, prefix=f"{API_PREFIX}/payments", tags=["Payments"])
app.include_router(inventory_router, prefix=f"{API_PREFIX}/inventory", tags=["Inventory"])
app.include_router(exchange_router, prefix=f"{API_PREFIX}/exchange", tags=["EcoSous Exchange"])
app.include_router(donations_router, prefix=f"{API_PREFIX}/donations", tags=["Donations & Credits"])
app.include_router(ai_router, prefix=f"{API_PREFIX}/ml", tags=["AI & Pricing"])
app.include_router(analytics_router, prefix=f"{API_PREFIX}/analytics", tags=["Analytics"])


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Verify API process readiness."""
    return {"status": "ok", "service": "AnnSetu API"}
