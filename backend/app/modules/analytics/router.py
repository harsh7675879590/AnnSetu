"""API router for the analytics module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the analytics module."""
    return {"module": "analytics", "status": "ok"}
