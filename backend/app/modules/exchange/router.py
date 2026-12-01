"""API router for the exchange module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the exchange module."""
    return {"module": "exchange", "status": "ok"}
