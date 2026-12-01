"""Domain exceptions mapped to consistent JSON error payloads."""

from fastapi import HTTPException, status


class AppError(HTTPException):
    """Base HTTP exception carrying a machine-readable error_code."""

    def __init__(self, status_code: int, detail: str, error_code: str) -> None:
        super().__init__(status_code=status_code, detail={"detail": detail, "error_code": error_code})


class NotFoundError(AppError):
    def __init__(self, resource: str) -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, f"{resource} not found", "NOT_FOUND")


class ForbiddenError(AppError):
    def __init__(self, detail: str = "Insufficient permissions", error_code: str = "FORBIDDEN") -> None:
        super().__init__(status.HTTP_403_FORBIDDEN, detail, error_code)


class ConflictError(AppError):
    def __init__(self, detail: str, error_code: str = "CONFLICT") -> None:
        super().__init__(status.HTTP_409_CONFLICT, detail, error_code)


class BadRequestError(AppError):
    def __init__(self, detail: str, error_code: str = "BAD_REQUEST") -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, detail, error_code)
