"""API router for the users module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the users module."""
    return {"module": "users", "status": "ok"}
