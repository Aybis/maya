from fastapi import APIRouter, Depends, Header, HTTPException, status, Query
from typing import Optional
from app.utils.auth import decode_token
from app.services.analytics_service import analytics_service

router = APIRouter()


def get_current_user_id(authorization: Optional[str] = Header(None)) -> str:
    """Extract user ID from JWT token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization",
        )

    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    return payload.get("sub")


@router.get("/stats")
async def get_user_stats(user_id: str = Depends(get_current_user_id)):
    """Get aggregate statistics for the user."""
    stats = analytics_service.get_user_stats(user_id)
    return stats


@router.get("/timeline")
async def get_timeline_stats(
    days: int = Query(30, ge=1, le=365),
    user_id: str = Depends(get_current_user_id),
):
    """Get statistics over time (last N days)."""
    stats = analytics_service.get_timeline_stats(user_id, days)
    return stats


@router.get("/providers")
async def get_provider_comparison(user_id: str = Depends(get_current_user_id)):
    """Compare performance across LLM providers."""
    comparison = analytics_service.get_provider_comparison(user_id)
    return comparison
