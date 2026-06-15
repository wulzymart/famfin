"""Savings advice engine for FamFin.

Analyzes spending patterns and budget status to generate
personalized savings suggestions using AI.
"""

import json
import logging
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompts import SAVINGS_ADVICE_PROMPT
from app.ai.provider_factory import get_provider
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.dashboard import SavingsSuggestion

logger = logging.getLogger(__name__)

_SUMMARY_MONTHS = 3


async def _fetch_spending_summary(db: AsyncSession, user_id: int) -> dict:
    """Aggregate recent spending by category.

    Returns a dict with:
      - period_start: start date of analysis window
      - period_end: end date of analysis window
      - total_spent: total spending in the period
      - top_categories: list of {name, total, count}
    """
    period_end = date.today()
    period_start = period_end - timedelta(days=_SUMMARY_MONTHS * 30)

    # Top spending categories by total amount
    stmt = (
        select(
            Category.name,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= period_start,
            Transaction.date <= period_end,
        )
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(10)
    )
    rows = (await db.execute(stmt)).all()

    total_spent = sum(row.total for row in rows)
    top_categories = [
        {
            "name": row.name,
            "total": round(row.total, 2),
            "count": row.count,
        }
        for row in rows
    ]

    return {
        "period_start": period_start.isoformat(),
        "period_end": period_end.isoformat(),
        "total_spent": round(total_spent, 2),
        "top_categories": top_categories,
    }


async def _fetch_budget_status(db: AsyncSession, user_id: int) -> list[dict]:
    """Compare actual spending against active budgets.

    Returns a list of dicts with budget info and spending comparison.
    """
    period_start = date.today() - timedelta(days=30)

    # Subquery: spending per category in the last 30 days
    spending_subq = (
        select(
            Transaction.category_id,
            func.sum(Transaction.amount).label("spent"),
        )
        .where(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            Transaction.date >= period_start,
        )
        .group_by(Transaction.category_id)
        .subquery()
    )

    # Join budgets with spending
    from app.models.budget import Budget

    stmt = (
        select(
            Category.name,
            Budget.amount.label("budget_amount"),
            func.coalesce(spending_subq.c.spent, 0).label("spent"),
        )
        .join(Budget, Budget.category_id == Category.id)
        .outerjoin(spending_subq, spending_subq.c.category_id == Category.id)
        .where(
            Budget.user_id == user_id,
            Budget.is_active.is_(True),
        )
    )
    rows = (await db.execute(stmt)).all()

    result = []
    for row in rows:
        budget_amount = row.budget_amount or 0
        spent = float(row.spent or 0)
        pct = (spent / budget_amount * 100) if budget_amount > 0 else 0
        result.append(
            {
                "category": row.name,
                "budget": round(budget_amount, 2),
                "spent": round(spent, 2),
                "percent_used": round(min(pct, 999), 1),
                "status": (
                    "over" if pct > 100
                    else "near" if pct >= 80
                    else "under"
                ),
            }
        )

    return result


def _build_prompt_context(
    spending_summary: dict,
    budget_status: list[dict],
) -> tuple[str, str]:
    """Build the formatted strings for the AI prompt."""
    lines = []
    lines.append(
        f"Analysis period: {spending_summary['period_start']} to "
        f"{spending_summary['period_end']}"
    )
    lines.append(f"Total spent: ₦{spending_summary['total_spent']:,.2f}")
    lines.append("")
    lines.append("Top spending categories:")
    for cat in spending_summary["top_categories"]:
        lines.append(
            f"  - {cat['name']}: ₦{cat['total']:,.2f} "
            f"({cat['count']} transactions)"
        )
    if not spending_summary["top_categories"]:
        lines.append("  No spending recorded in this period.")
    spending_text = "\n".join(lines)

    if budget_status:
        budget_lines = []
        for b in budget_status:
            tag = ""
            if b["status"] == "over":
                tag = " [OVER BUDGET]"
            elif b["status"] == "near":
                tag = " [NEAR LIMIT]"
            budget_lines.append(
                f"  - {b['category']}: budget ₦{b['budget']:,.2f}, "
                f"spent ₦{b['spent']:,.2f} ({b['percent_used']}%){tag}"
            )
        budget_text = "\n".join(budget_lines)
    else:
        budget_text = "  No budgets configured."

    return spending_text, budget_text


def _parse_ai_response(raw: str) -> list[SavingsSuggestion]:
    """Parse the AI provider's JSON response into SavingsSuggestion objects."""
    text = raw.strip()

    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove first line (```json or ```)
        lines = lines[1:]
        # Remove last line if it's ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.warning("Failed to parse AI response as JSON: %s", exc)
        return []

    if not isinstance(data, list):
        logger.warning("AI response is not a JSON array, got %s", type(data).__name__)
        return []

    suggestions = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            suggestions.append(
                SavingsSuggestion(
                    message=str(item.get("message", "")),
                    category=item.get("category") or None,
                    potential_savings=(
                        float(item["potential_savings"])
                        if item.get("potential_savings") is not None
                        else None
                    ),
                )
            )
        except (ValueError, TypeError) as exc:
            logger.warning("Skipping invalid suggestion entry: %s", exc)
            continue

    return suggestions


async def get_savings_suggestions(
    db: AsyncSession,
    user_id: int,
) -> list[SavingsSuggestion]:
    """Generate personalized savings suggestions for a user.

    Queries recent spending patterns and budget status, then uses the
    AI provider to generate actionable savings advice.

    Args:
        db: Async database session.
        user_id: The user to generate suggestions for.

    Returns:
        A list of SavingsSuggestion objects. Returns an empty list if
        the AI provider fails or no spending data is available.
    """
    spending_summary = await _fetch_spending_summary(db, user_id)

    if not spending_summary["top_categories"]:
        logger.info("No spending data for user %d, skipping savings advice.", user_id)
        return []

    budget_status = await _fetch_budget_status(db, user_id)

    spending_text, budget_text = _build_prompt_context(
        spending_summary, budget_status
    )

    prompt = SAVINGS_ADVICE_PROMPT.format(
        spending_summary=spending_text,
        budget_status=budget_text,
    )

    try:
        provider = get_provider("savings")
        response = await provider.chat(
            messages=[{"role": "user", "content": prompt}]
        )
    except Exception as exc:
        logger.error(
            "AI provider failed for savings advice (user %d): %s",
            user_id,
            exc,
        )
        return []

    return _parse_ai_response(response)
