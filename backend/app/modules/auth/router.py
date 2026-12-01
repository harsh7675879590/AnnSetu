"""API router for the auth module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the auth module."""
    return {"module": "auth", "status": "ok"}
