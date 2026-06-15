"""AI-powered expense categorizer for FamFin.

Uses the AI provider to categorize transaction descriptions into
predefined categories, with Nigerian context awareness.
"""

import json
import logging

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompts import CATEGORIZE_PROMPT
from app.ai.provider_factory import get_provider
from app.models.category import Category

logger = logging.getLogger(__name__)

# Fallback category names when AI fails
_FALLBACK_INCOME = "Other Income"
_FALLBACK_EXPENSE = "Other Expense"

# Standard category names the AI may return
_STANDARD_CATEGORIES = {
    "Food & Dining", "Transport", "Groceries", "Utilities", "Rent/Housing",
    "Healthcare", "Education", "Entertainment", "Clothing", "Personal Care",
    "Gifts/Donations", "Savings", "Airtime/Data", "Church Offering",
    "Salary", "Business Income", "Investment Returns", "Other Income",
    "Other Expense",
}


def _strip_markdown(text: str) -> str:
    """Remove markdown code fences from AI response."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]  # Remove opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]  # Remove closing fence
        text = "\n".join(lines).strip()
    return text


def _parse_ai_response(raw: str) -> tuple[str | None, float]:
    """Parse the AI provider's JSON response.

    Returns:
        A tuple of (category_id_str, confidence). category_id_str is the
        category name string from the prompt's response format.
    """
    text = _strip_markdown(raw)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.warning("Failed to parse categorizer JSON response: %s", exc)
        return None, 0.0

    if not isinstance(data, dict):
        logger.warning("Categorizer response is not a JSON object, got %s", type(data).__name__)
        return None, 0.0

    category_id = data.get("category_id")
    confidence = float(data.get("confidence", 0.0))

    if not category_id or not isinstance(category_id, str):
        logger.warning("Categorizer response missing valid category_id")
        return None, 0.0

    return category_id, confidence


async def _resolve_category(
    db: AsyncSession,
    user_id: int,
    category_name: str,
) -> Category | None:
    """Look up a category by name, checking user-specific and global categories.

    Args:
        db: Async database session.
        user_id: The user ID to scope the lookup.
        category_name: The category name to resolve.

    Returns:
        The matching Category object, or None if not found.
    """
    stmt = (
        select(Category)
        .where(Category.name == category_name)
        .where(Category.is_active.is_(True))
        .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
        .limit(1)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def _get_fallback_category(
    db: AsyncSession,
    user_id: int,
    tx_type: str = "expense",
) -> Category:
    """Return a fallback 'Other' category when AI categorization fails.

    Args:
        db: Async database session.
        user_id: The user ID to scope the lookup.
        tx_type: Either 'income' or 'expense' to pick the right fallback.

    Returns:
        A Category object for the fallback.
    """
    fallback_name = _FALLBACK_INCOME if tx_type == "income" else _FALLBACK_EXPENSE
    category = await _resolve_category(db, user_id, fallback_name)
    if category is not None:
        return category

    # Last resort: return any active category for the user
    stmt = (
        select(Category)
        .where(Category.is_active.is_(True))
        .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
        .limit(1)
    )
    result = await db.execute(stmt)
    fallback = result.scalar_one_or_none()
    if fallback is not None:
        return fallback

    raise RuntimeError(
        "No categories available in the database. Run seed_categories first."
    )


async def categorize_expense(
    db: AsyncSession,
    user_id: int,
    description: str,
) -> Category:
    """Categorize a transaction description using AI.

    Sends the description to the AI provider with the CATEGORIZE_PROMPT
    and resolves the returned category name to a Category object.

    Args:
        db: Async database session.
        user_id: The user ID for category scoping.
        description: The transaction description to categorize.

    Returns:
        A Category object. Falls back to "Other Expense" or "Other Income"
        if the AI provider fails or returns an unresolvable category.
    """
    prompt = CATEGORIZE_PROMPT.format(description=description)

    try:
        provider = get_provider("chat")
        response = await provider.chat(
            messages=[{"role": "user", "content": prompt}]
        )
    except Exception as exc:
        logger.error(
            "AI provider failed for categorization (user %d, desc=%r): %s",
            user_id,
            description,
            exc,
        )
        return await _get_fallback_category(db, user_id, "expense")

    category_name, confidence = _parse_ai_response(response)

    if category_name is None:
        logger.warning(
            "AI categorization returned no valid category for %r, using fallback.",
            description,
        )
        return await _get_fallback_category(db, user_id, "expense")

    # Try to resolve the category
    category = await _resolve_category(db, user_id, category_name)
    if category is not None:
        logger.debug(
            "Categorized %r as %r (confidence=%.2f)",
            description,
            category.name,
            confidence,
        )
        return category

    # If the AI returned a non-standard name, try fuzzy match against standard names
    for std_name in _STANDARD_CATEGORIES:
        if std_name.lower() == category_name.lower():
            category = await _resolve_category(db, user_id, std_name)
            if category is not None:
                return category

    logger.warning(
        "AI returned category %r which does not match any known category. "
        "Using fallback for %r.",
        category_name,
        description,
    )
    # Determine fallback type from the category name
    income_names = {"Salary", "Business Income", "Investment Returns", "Other Income"}
    tx_type = "income" if category_name in income_names else "expense"
    return await _get_fallback_category(db, user_id, tx_type)
