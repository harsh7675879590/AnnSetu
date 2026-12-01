"""API router for the inventory module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the inventory module."""
    return {"module": "inventory", "status": "ok"}
