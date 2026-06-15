"""Dashboard service for FamFin."""

import logging
from datetime import date, timedelta

import sqlalchemy as sa
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.savings_advice import get_savings_suggestions
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    SavingsSuggestion,
    TrendItem,
)

logger = logging.getLogger(__name__)


def _parse_period(period: str, date_str: str | None) -> tuple[date, date]:
    """Compute start and end dates from a period label and optional date anchor.

    Args:
        period: One of 'daily', 'weekly', 'monthly', 'yearly'.
        date_str: ISO date or month string (YYYY-MM-DD or YYYY-MM).
                Defaults to today if not provided.

    Returns:
        Tuple of (start_date, end_date) for the period window.
    """
    if date_str and len(date_str) == 7:
        # YYYY-MM format
        anchor = date.fromisoformat(f"{date_str}-01")
    elif date_str:
        anchor = date.fromisoformat(date_str)
    else:
        anchor = date.today()

    if period == "daily":
        return anchor, anchor

    if period == "weekly":
        start = anchor - timedelta(days=anchor.weekday())
        end = start + timedelta(days=6)
        return start, end

    if period == "monthly":
        start = anchor.replace(day=1)
        # Last day of month
        if anchor.month == 12:
            end = anchor.replace(year=anchor.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = anchor.replace(month=anchor.month + 1, day=1) - timedelta(days=1)
        return start, end

    if period == "yearly":
        start = anchor.replace(month=1, day=1)
        end = anchor.replace(month=12, day=31)
        return start, end

    raise ValueError(f"Invalid period: {period}")


async def get_dashboard_summary(
    db: AsyncSession,
    user_id: int,
    period: str,
    date_str: str | None = None,
) -> DashboardSummary:
    """Aggregate income, expenses, and savings for a given period."""
    start, end = _parse_period(period, date_str)

    income_q = (
        select(func.coalesce(func.sum(Transaction.amount), 0.0))
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "income",
            Transaction.date >= start,
            Transaction.date <= end,
        )
    )
    expense_q = (
        select(func.coalesce(func.sum(Transaction.amount), 0.0))
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start,
            Transaction.date <= end,
        )
    )
    count_q = (
        select(func.count(Transaction.id))
        .where(
            Transaction.user_id == user_id,
            Transaction.date >= start,
            Transaction.date <= end,
        )
    )

    total_income = float((await db.execute(income_q)).scalar_one())
    total_expense = float((await db.execute(expense_q)).scalar_one())
    transaction_count = (await db.execute(count_q)).scalar_one()
    net_savings = total_income - total_expense

    savings_rate = 0.0
    if total_income > 0:
        savings_rate = round(net_savings / total_income, 4)
        savings_rate = max(0.0, min(1.0, savings_rate))

    resolved_period = period
    if period not in ("daily", "weekly", "monthly", "yearly"):
        resolved_period = "custom"

    return DashboardSummary(
        period=resolved_period,
        total_income=total_income,
        total_expense=total_expense,
        net_savings=net_savings,
        savings_rate=savings_rate,
        transaction_count=transaction_count,
    )


async def get_category_breakdown(
    db: AsyncSession,
    user_id: int,
    period: str,
    date_str: str | None = None,
) -> list[CategoryBreakdownItem]:
    """Return expense breakdown by category for the given period."""
    start, end = _parse_period(period, date_str)

    stmt = (
        select(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start,
            Transaction.date <= end,
        )
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    )
    rows = (await db.execute(stmt)).all()

    grand_total = sum(row.total for row in rows) if rows else 0.0

    return [
        CategoryBreakdownItem(
            category_id=row.id,
            category_name=row.name,
            category_color=row.color,
            total=round(float(row.total), 2),
            percentage=round(float(row.total) / grand_total * 100, 2) if grand_total > 0 else 0.0,
            count=row.count,
        )
        for row in rows
    ]


async def get_spending_trends(
    db: AsyncSession,
    user_id: int,
    period: str,
    date_str: str | None = None,
) -> list[TrendItem]:
    """Return daily income/expense trend data for the given period."""
    start, end = _parse_period(period, date_str)

    income_stmt = (
        select(
            Transaction.date,
            func.coalesce(func.sum(Transaction.amount), 0.0).label("income"),
        )
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "income",
            Transaction.date >= start,
            Transaction.date <= end,
        )
        .group_by(Transaction.date)
    )

    expense_stmt = (
        select(
            Transaction.date,
            func.coalesce(func.sum(Transaction.amount), 0.0).label("expense"),
        )
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= start,
            Transaction.date <= end,
        )
        .group_by(Transaction.date)
    )

    income_rows = {
        row.date: float(row.income)
        for row in (await db.execute(income_stmt)).all()
    }
    expense_rows = {
        row.date: float(row.expense)
        for row in (await db.execute(expense_stmt)).all()
    }

    all_dates = sorted(set(income_rows.keys()) | set(expense_rows.keys()))

    return [
        TrendItem(
            date=d,
            income=income_rows.get(d, 0.0),
            expense=expense_rows.get(d, 0.0),
        )
        for d in all_dates
    ]


async def get_savings_suggestions(
    db: AsyncSession, user_id: int
) -> list[SavingsSuggestion]:
    """Generate personalized savings suggestions using AI."""
    return await get_savings_suggestions(db, user_id)
