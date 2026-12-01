"""API router for the ai_engine module."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the ai_engine module."""
    return {"module": "ai_engine", "status": "ok"}
