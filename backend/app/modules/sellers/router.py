"""API router for the sellers module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the sellers module."""
    return {"module": "sellers", "status": "ok"}
