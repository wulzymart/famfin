"""Utility helpers for Telegram bot handlers."""

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from telegram import Update
from telegram.ext import Application, ContextTypes

from app.config import settings
from app.database import async_session_factory
from app.models.user import User

logger = logging.getLogger(__name__)

_LINKING_CODES: dict[str, int] = {}


def store_linking_code(code: str, user_id: int) -> None:
    """Store a linking code mapped to a FamFin user ID."""
    _LINKING_CODES[code] = user_id
    # Clean up codes older than 10 minutes (simple prune)
    if len(_LINKING_CODES) > 1000:
        _LINKING_CODES.clear()


def get_user_id_by_code(code: str) -> int | None:
    """Retrieve the user ID for a linking code, or None if not found."""
    return _LINKING_CODES.pop(code, None)


async def get_linked_user(telegram_id: int) -> User | None:
    """Look up a FamFin user by their Telegram ID."""
    async with async_session_factory() as db:
        result = await db.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()


async def link_telegram_user(telegram_id: int, user_id: int) -> bool:
    """Link a Telegram ID to a FamFin user account."""
    async with async_session_factory() as db:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user is None:
            return False
        user.telegram_id = telegram_id
        await db.commit()
        return True


def format_naira(amount: float) -> str:
    """Format a float amount as Nigerian Naira string."""
    if amount is None:
        return "₦0.00"
    sign = "-" if amount < 0 else ""
    return f"{sign}₦{abs(amount):,.2f}"


async def send_to_user(
    application: Application,
    telegram_id: int,
    text: str,
) -> None:
    """Send a message to a Telegram user by their Telegram ID."""
    await application.bot.send_message(chat_id=telegram_id, text=text)


def parse_period(period_str: str | None) -> tuple[str, str | None]:
    """Parse a period string into (period, date_str) for dashboard queries."""
    if period_str is None:
        return "monthly", None
    normalized = period_str.strip().lower()
    if normalized in ("week", "weekly", "w"):
        return "weekly", None
    if normalized in ("month", "monthly", "m"):
        return "monthly", None
    if normalized in ("year", "yearly", "y"):
        return "yearly", None
    return "monthly", None


async def _fetch_month_dashboard(user_id: int) -> dict:
    """Fetch current month income/expense/savings for a user."""
    today = datetime.now(tz=timezone.utc).date()
    first_of_month = today.replace(day=1)
    async with async_session_factory() as db:
        return await __get_month_data(db, user_id, first_of_month, today)


async def __get_month_data(db, user_id, start, end):
    """Query income and expense totals for a date range."""
    from sqlalchemy import func

    from app.models.transaction import Transaction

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
    total_income = (await db.execute(income_q)).scalar_one()
    total_expense = (await db.execute(expense_q)).scalar_one()
    return {
        "total_income": float(total_income),
        "total_expense": float(total_expense),
        "net": float(total_income) - float(total_expense),
        "month_label": start.strftime("%B %Y"),
    }
