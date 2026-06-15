"""Conversational AI chat engine for FamFin Telegram bot.

Answers natural language queries about finances using the AI provider
with recent transaction context injected into the prompt.
"""

import logging
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompts import CHAT_PROMPT
from app.ai.provider_factory import get_provider
from app.models.category import Category
from app.models.transaction import Transaction

logger = logging.getLogger(__name__)

# Number of recent transactions to include in context
_CONTEXT_LIMIT = 20
# Number of category summaries to include
_CATEGORY_SUMMARY_LIMIT = 10


def _format_naira(amount: float) -> str:
    """Format a float amount as Nigerian Naira string: ₦X,XXX.XX"""
    if amount is None:
        return "₦0.00"
    sign = "-" if amount < 0 else ""
    return f"{sign}₦{abs(amount):,.2f}"


async def _fetch_recent_transactions(
    db: AsyncSession,
    user_id: int,
    limit: int = _CONTEXT_LIMIT,
) -> list[dict]:
    """Fetch the most recent transactions for context."""
    stmt = (
        select(Transaction, Category.name)
        .outerjoin(Category, Transaction.category_id == Category.id)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc(), Transaction.id.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.all()
    txns = []
    for txn, cat_name in rows:
        txns.append({
            "date": str(txn.date),
            "type": txn.type,
            "amount": txn.amount,
            "description": txn.description or "",
            "category": cat_name or "Uncategorized",
        })
    return txns


async def _fetch_monthly_summary(
    db: AsyncSession,
    user_id: int,
) -> dict:
    """Fetch current month's income/expense totals."""
    today = date.today()
    first_of_month = today.replace(day=1)

    income_stmt = select(
        func.coalesce(func.sum(Transaction.amount), 0.0)
    ).where(
        Transaction.user_id == user_id,
        Transaction.type == "income",
        Transaction.date >= first_of_month,
        Transaction.date <= today,
    )
    expense_stmt = select(
        func.coalesce(func.sum(Transaction.amount), 0.0)
    ).where(
        Transaction.user_id == user_id,
        Transaction.type == "expense",
        Transaction.date >= first_of_month,
        Transaction.date <= today,
    )

    total_income = (await db.execute(income_stmt)).scalar_one()
    total_expense = (await db.execute(expense_stmt)).scalar_one()

    return {
        "total_income": float(total_income),
        "total_expense": float(total_expense),
        "net": float(total_income) - float(total_expense),
        "month": today.strftime("%B %Y"),
    }


async def _fetch_category_spending(
    db: AsyncSession,
    user_id: int,
    limit: int = _CATEGORY_SUMMARY_LIMIT,
) -> list[dict]:
    """Fetch current month's spending grouped by category."""
    today = date.today()
    first_of_month = today.replace(day=1)

    stmt = (
        select(
            Category.name,
            func.coalesce(func.sum(Transaction.amount), 0.0),
        )
        .select_from(Transaction)
        .outerjoin(Category, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= first_of_month,
            Transaction.date <= today,
        )
        .group_by(Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [
        {"category": name or "Uncategorized", "total": float(total)}
        for name, total in rows
    ]


def _build_context_block(
    recent_txns: list[dict],
    monthly: dict,
    category_spending: list[dict],
) -> str:
    """Build a human-readable context block for the AI prompt."""
    lines = []
    lines.append(f"=== Financial Context ({monthly['month']}) ===")
    lines.append(
        f"Monthly Income: {_format_naira(monthly['total_income'])} | "
        f"Expenses: {_format_naira(monthly['total_expense'])} | "
        f"Net: {_format_naira(monthly['net'])}"
    )

    if category_spending:
        lines.append("\n--- Spending by Category ---")
        for item in category_spending:
            lines.append(
                f"  {item['category']}: {_format_naira(item['total'])}"
            )

    if recent_txns:
        lines.append(f"\n--- Last {len(recent_txns)} Transactions ---")
        for txn in recent_txns:
            lines.append(
                f"  [{txn['date']}] {txn['type'].upper()} "
                f"{_format_naira(txn['amount'])} - "
                f"{txn['description']} ({txn['category']})"
            )

    lines.append("=" * 40)
    return "\n".join(lines)


async def process_message(
    db: AsyncSession,
    user_id: int,
    message: str,
) -> str:
    """Process a natural language finance query and return a response.

    Fetches recent transaction context, injects it into the AI prompt,
    and returns the AI's response. Falls back to a helpful message
    if the AI provider is unavailable.

    Args:
        db: Async database session.
        user_id: The user ID for data scoping.
        message: The user's natural language query.

    Returns:
        A human-readable response string.
    """
    try:
        recent_txns = await _fetch_recent_transactions(db, user_id)
        monthly = await _fetch_monthly_summary(db, user_id)
        category_spending = await _fetch_category_spending(db, user_id)
    except Exception as exc:
        logger.error("Failed to fetch context for user %d: %s", user_id, exc)
        recent_txns, monthly, category_spending = [], {
            "total_income": 0.0, "total_expense": 0.0, "net": 0.0,
            "month": date.today().strftime("%B %Y"),
        }, []

    context_block = _build_context_block(recent_txns, monthly, category_spending)

    messages = [
        {"role": "system", "content": CHAT_PROMPT},
        {"role": "user", "content": f"{context_block}\n\nUser question: {message}"},
    ]

    try:
        provider = get_provider("chat")
        response = await provider.chat(messages=messages)
        if not response or not response.strip():
            logger.warning("Empty AI response for user %d query: %r", user_id, message)
            return (
                "I wasn't able to generate a response right now. "
                "Please try again in a moment."
            )
        return response.strip()
    except Exception as exc:
        logger.error(
            "AI provider failed for chat (user %d, query=%r): %s",
            user_id, message, exc,
        )
        return _fallback_response(message, monthly)


def _fallback_response(message: str, monthly: dict) -> str:
    """Generate a simple fallback response when the AI provider fails.

    Provides basic answers for common queries using pre-fetched data.
    """
    msg_lower = message.lower()
    month_label = monthly.get("month", date.today().strftime("%B %Y"))

    if any(kw in msg_lower for kw in ("spend", "expense", "spent")) and any(
        kw in msg_lower for kw in ("month", "this month", month_label.lower())
    ):
        return (
            f"So far in {month_label}, you've spent "
            f"{_format_naira(monthly['total_expense'])} "
            f"against an income of {_format_naira(monthly['total_income'])}. "
            f"Net: {_format_naira(monthly['net'])}.\n\n"
            f"I'm having trouble connecting to my AI brain right now, "
            f"but that's your summary!"
        )

    if any(kw in msg_lower for kw in ("income", "earn", "salary", "made")):
        return (
            f"Your total income this month ({month_label}) is "
            f"{_format_naira(monthly['total_income'])}.\n\n"
            f"I'm having trouble with my AI connection, "
            f"but I could pull that figure for you!"
        )

    if any(kw in msg_lower for kw in ("sav", "left over", "remaining")):
        return (
            f"This month ({month_label}), your net savings is "
            f"{_format_naira(monthly['net'])} "
            f"(Income: {_format_naira(monthly['total_income'])} - "
            f"Expenses: {_format_naira(monthly['total_expense'])}).\n\n"
            f"Note: My AI brain is temporarily offline, "
            f"but I grabbed that from your data!"
        )

    return (
        "I'm having trouble connecting to my AI assistant right now. "
        "Here's what I know for this month:\n"
        f"  Income: {_format_naira(monthly['total_income'])}\n"
        f"  Expenses: {_format_naira(monthly['total_expense'])}\n"
        f"  Net: {_format_naira(monthly['net'])}\n\n"
        "Please try your question again in a moment!"
    )
