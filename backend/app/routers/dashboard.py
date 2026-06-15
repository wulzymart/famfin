"""Dashboard router for FamFin."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Literal

from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    SavingsSuggestion,
    TrendItem,
)
from app.schemas.transaction import TransactionResponse
from app.services.dashboard_service import (
    get_category_breakdown,
    get_dashboard_summary,
    get_savings_suggestions as get_savings_suggestions_svc,
    get_spending_trends,
)
from app.services.transaction_service import get_transactions
from app.utils.security import get_current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(
    period: Literal["daily", "weekly", "monthly", "yearly"] = Query(
        "monthly", description="Aggregation period"
    ),
    date: Optional[str] = Query(
        None,
        description="Anchor date (YYYY-MM-DD) or month (YYYY-MM). Defaults to today.",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard summary (income, expenses, savings) for a period."""
    try:
        return await get_dashboard_summary(
            db, current_user.id, period, date
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )


@router.get("/categories", response_model=list[CategoryBreakdownItem])
async def dashboard_categories(
    period: Literal["daily", "weekly", "monthly", "yearly"] = Query(
        "monthly", description="Aggregation period"
    ),
    date: Optional[str] = Query(
        None,
        description="Anchor date (YYYY-MM-DD) or month (YYYY-MM). Defaults to today.",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get spending breakdown by category for a period."""
    try:
        return await get_category_breakdown(
            db, current_user.id, period, date
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )


@router.get("/trends", response_model=list[TrendItem])
async def dashboard_trends(
    period: Literal["daily", "weekly", "monthly", "yearly"] = Query(
        "monthly", description="Aggregation period"
    ),
    date: Optional[str] = Query(
        None,
        description="Anchor date (YYYY-MM-DD) or month (YYYY-MM). Defaults to today.",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get daily spending trends for a period."""
    try:
        return await get_spending_trends(
            db, current_user.id, period, date
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )


@router.get("/savings-suggestions", response_model=list[SavingsSuggestion])
async def dashboard_savings_suggestions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get AI-generated savings suggestions."""
    return await get_savings_suggestions_svc(db, current_user.id)


@router.get("/recent", response_model=list[TransactionResponse])
async def dashboard_recent(
    limit: int = Query(10, ge=1, le=50, description="Number of recent transactions"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the most recent transactions."""
    result = await get_transactions(
        db, current_user.id, page=1, limit=limit
    )
    return [
        TransactionResponse.model_validate(t) for t in result["items"]
    ]
