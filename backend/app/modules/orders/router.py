"""API router for the orders module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the orders module."""
    return {"module": "orders", "status": "ok"}
