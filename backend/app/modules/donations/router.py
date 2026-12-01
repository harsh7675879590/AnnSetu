"""API router for the donations module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the donations module."""
    return {"module": "donations", "status": "ok"}
