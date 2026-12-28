"""Shared public error contract for the legacy and v1 API."""

from typing import NoReturn

from fastapi import HTTPException

from core.exceptions import SecurityError, ToolApprovalRequiredError, ZenthonError
from core.logger import logger


def raise_operation_error(error: Exception) -> NoReturn:
    """Map expected local failures without exposing raw internal details."""
    if isinstance(error, ZenthonError):
        status = 400
        if isinstance(error, ToolApprovalRequiredError):
            status = 409
        elif isinstance(error, SecurityError):
            status = 403
        raise HTTPException(
            status_code=status,
            detail={"code": error.code, "message": error.message},
        ) from error
    logger.error(f"Unhandled local API error: {type(error).__name__}: {error}")
    raise HTTPException(
        status_code=500,
        detail={
            "code": "INTERNAL_OPERATION_ERROR",
            "message": "The local operation could not be completed. Inspect the local application log.",
        },
    ) from error
