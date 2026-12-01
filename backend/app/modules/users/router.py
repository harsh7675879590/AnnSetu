"""API router for the users module."""

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import get_current_token_payload
from app.database.session import get_db
from app.modules.users.schemas import UserOut, UserUpdate
from app.modules.users.service import UserService

router = APIRouter()


@router.get("/ping")
def ping() -> dict[str, str]:
    """Health ping for the users module."""
    return {"module": "users", "status": "ok"}


@router.get("/me", response_model=UserOut)
def get_me(
    payload: dict[str, Any] = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
) -> Any:
    return UserService(db).get_by_id(uuid.UUID(payload["sub"]))


@router.patch("/me", response_model=UserOut)
def update_me(
    data: UserUpdate,
    payload: dict[str, Any] = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
) -> Any:
    return UserService(db).update_profile(uuid.UUID(payload["sub"]), data)
