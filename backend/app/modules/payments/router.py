"""API router for the payments module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the payments module."""
    return {"module": "payments", "status": "ok"}
