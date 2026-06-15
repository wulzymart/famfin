"""Natural language transaction parser for FamFin.

Parses freeform text (including Nigerian English and Pidgin) into
structured transaction data using AI.
"""

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompts import NLP_PARSE_PROMPT
from app.ai.provider_factory import get_provider
from app.models.category import Category

logger = logging.getLogger(__name__)

# Maps lowercase/variant category hints to canonical category names
_CATEGORY_MAP = {
    "food & dining": "Food & Dining", "food and dining": "Food & Dining",
    "transport": "Transport", "groceries": "Groceries",
    "utilities": "Utilities", "rent/housing": "Rent/Housing",
    "rent": "Rent/Housing", "housing": "Rent/Housing",
    "healthcare": "Healthcare", "education": "Education",
    "entertainment": "Entertainment", "clothing": "Clothing",
    "personal care": "Personal Care", "gifts/donations": "Gifts/Donations",
    "gifts": "Gifts/Donations", "donations": "Gifts/Donations",
    "savings": "Savings", "airtime/data": "Airtime/Data",
    "airtime": "Airtime/Data", "data": "Airtime/Data",
    "church offering": "Church Offering", "offering": "Church Offering",
    "tithe": "Church Offering", "salary": "Salary",
    "business income": "Business Income",
    "investment returns": "Investment Returns",
    "other income": "Other Income", "other expense": "Other Expense",
}


@dataclass
class ParsedTransaction:
    """Structured result from parsing natural language transaction text."""
    amount: float
    description: str
    category_hint: str | None = None
    category_id: int | None = None
    date: date = field(default_factory=date.today)
    type: str = "expense"
    raw_text: str = ""


def _strip_markdown(text: str) -> str:
    """Remove markdown code fences from AI response."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def _normalize_amount(amount_val) -> float:
    """Normalize an amount to float. Handles string 'k' suffix."""
    if isinstance(amount_val, (int, float)):
        return float(amount_val)
    if isinstance(amount_val, str):
        cleaned = amount_val.strip().replace(",", "").replace("₦", "").strip()
        match = re.match(r"^([\d.]+)\s*k$", cleaned, re.IGNORECASE)
        if match:
            return float(match.group(1)) * 1000
        try:
            return float(cleaned)
        except ValueError:
            pass
    raise ValueError(f"Cannot parse amount: {amount_val!r}")


def _resolve_date(date_str: str | None) -> date:
    """Resolve a date string, handling relative terms."""
    if date_str is None:
        return date.today()
    normalized = date_str.strip().lower()
    if normalized in ("<today>", "today", "now"):
        return date.today()
    if normalized in ("<yesterday>", "yesterday"):
        return date.today() - timedelta(days=1)
    try:
        return date.fromisoformat(date_str.strip())
    except (ValueError, AttributeError):
        logger.warning("Could not parse date %r, defaulting to today.", date_str)
        return date.today()


def _normalize_type(type_str: str) -> str:
    """Normalize transaction type to 'income' or 'expense'."""
    if type_str.strip().lower() in ("income", "credit", "received"):
        return "income"
    return "expense"


def _parse_ai_response(raw: str) -> dict:
    """Parse the AI provider's JSON response into a dict."""
    text = _strip_markdown(raw)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.warning("Failed to parse NLP JSON response: %s", exc)
        return {"amount": None, "description": "", "category_hint": None, "date": None, "type": "expense"}
    if not isinstance(data, dict):
        logger.warning("NLP response is not a JSON object, got %s", type(data).__name__)
        return {"amount": None, "description": "", "category_hint": None, "date": None, "type": "expense"}
    return {
        "amount": data.get("amount"), "description": data.get("description", ""),
        "category_hint": data.get("category_hint"), "date": data.get("date"),
        "type": data.get("type", "expense"),
    }


async def _resolve_category_hint(db: AsyncSession, user_id: int, hint: str | None) -> tuple[str | None, int | None]:
    """Resolve a category hint to (canonical_name, category_id)."""
    if hint is None:
        return None, None
    hint_lower = hint.lower().strip()
    standard_name = _CATEGORY_MAP.get(hint_lower, hint)
    # Try direct lookup
    stmt = (
        select(Category).where(Category.name == standard_name)
        .where(Category.is_active.is_(True))
        .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
        .limit(1)
    )
    result = await db.execute(stmt)
    category = result.scalar_one_or_none()
    if category is not None:
        return standard_name, category.id
    # Try case-insensitive match against the map
    for db_name, mapped_name in _CATEGORY_MAP.items():
        if db_name == hint_lower and mapped_name != standard_name:
            stmt = (
                select(Category).where(Category.name == mapped_name)
                .where(Category.is_active.is_(True))
                .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
                .limit(1)
            )
            result = await db.execute(stmt)
            category = result.scalar_one_or_none()
            if category is not None:
                return mapped_name, category.id
    return hint, None


def _fallback_parse(text: str) -> ParsedTransaction:
    """Rule-based fallback parsing when AI fails. Extracts amount and type via regex."""
    amount = None
    tx_type = "expense"
    amount_match = re.search(
        r"(?:₦\s*|n)?\s*([\d,]+\.?\d*)\s*(k)?(?:\s*(?:ngn|naira|n))?\b",
        text, re.IGNORECASE,
    )
    if amount_match:
        raw_amount = amount_match.group(1).replace(",", "")
        multiplier = 1000 if amount_match.group(2) else 1
        try:
            amount = float(raw_amount) * multiplier
        except ValueError:
            pass
    income_keywords = {"received", "got", "salary", "freelance", "payment", "income", "sent to me"}
    if any(kw in text.lower() for kw in income_keywords):
        tx_type = "income"
    return ParsedTransaction(
        amount=amount if amount is not None else 0.0,
        description=text.strip(), category_hint=None, category_id=None,
        date=date.today(), type=tx_type, raw_text=text,
    )


async def parse_expense_text(db: AsyncSession, user_id: int, text: str) -> ParsedTransaction:
    """Parse natural language text into a structured transaction.

    Handles Nigerian English and Pidgin context. Uses the AI provider
    first, with a rule-based regex fallback if the AI fails.

    Args:
        db: Async database session.
        user_id: The user ID for category scoping.
        text: Freeform text to parse (e.g., "Spent 5000 on Bolt to VI").

    Returns:
        A ParsedTransaction with structured transaction data.
    """
    prompt = NLP_PARSE_PROMPT.format(message=text)
    try:
        provider = get_provider("parser")
        response = await provider.chat(messages=[{"role": "user", "content": prompt}])
    except Exception as exc:
        logger.error("AI provider failed for NLP parsing (user %d, text=%r): %s", user_id, text, exc)
        return _fallback_parse(text)

    parsed = _parse_ai_response(response)

    # Normalize amount
    amount = 0.0
    if parsed.get("amount") is not None:
        try:
            amount = _normalize_amount(parsed["amount"])
        except ValueError as exc:
            logger.warning("Failed to normalize amount: %s", exc)
            amount = _fallback_parse(text).amount
    if amount == 0.0:
        amount = _fallback_parse(text).amount

    description = parsed.get("description") or text.strip()
    tx_type = _normalize_type(parsed.get("type", "expense"))
    tx_date = _resolve_date(parsed.get("date"))
    resolved_name, category_id = await _resolve_category_hint(db, user_id, parsed.get("category_hint"))

    logger.debug(
        "Parsed: amount=%.2f, desc=%r, type=%s, category=%s, date=%s",
        amount, description, tx_type, resolved_name or "unknown", tx_date,
    )
    return ParsedTransaction(
        amount=amount, description=description,
        category_hint=resolved_name or parsed.get("category_hint"),
        category_id=category_id, date=tx_date, type=tx_type, raw_text=text,
    )
