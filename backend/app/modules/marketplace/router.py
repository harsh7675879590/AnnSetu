"""API router for the marketplace module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the marketplace module."""
    return {"module": "marketplace", "status": "ok"}
