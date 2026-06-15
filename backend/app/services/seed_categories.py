"""Seed default Nigerian categories for FamFin."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category

DEFAULT_CATEGORIES: list[dict] = [
    # Expense categories
    {"name": "Food & Dining", "type": "expense", "icon": "\U0001f37d\ufe0f",
     "color": "#FF6384", "budget_limit": None},
    {"name": "Transport", "type": "expense", "icon": "\U0001f697",
     "color": "#36A2EB", "budget_limit": None},
    {"name": "Groceries", "type": "expense", "icon": "\U0001f6d2",
     "color": "#FFCE56", "budget_limit": None},
    {"name": "Utilities", "type": "expense", "icon": "\U0001f4a1",
     "color": "#4BC0C0", "budget_limit": None},
    {"name": "Rent/Housing", "type": "expense", "icon": "\U0001f3e0",
     "color": "#9966FF", "budget_limit": None},
    {"name": "Healthcare", "type": "expense", "icon": "\U0001f3e5",
     "color": "#FF9F40", "budget_limit": None},
    {"name": "Education", "type": "expense", "icon": "\U0001f4da",
     "color": "#C9CBCF", "budget_limit": None},
    {"name": "Entertainment", "type": "expense", "icon": "\U0001f3ac",
     "color": "#7BC225", "budget_limit": None},
    {"name": "Clothing", "type": "expense", "icon": "\U0001f457",
     "color": "#E8C3B9", "budget_limit": None},
    {"name": "Personal Care", "type": "expense", "icon": "\U0001f485",
     "color": "#66BB6A", "budget_limit": None},
    {"name": "Gifts/Donations", "type": "expense", "icon": "\U0001f381",
     "color": "#AB47BC", "budget_limit": None},
    {"name": "Savings", "type": "expense", "icon": "\U0001f4b0",
     "color": "#26A69A", "budget_limit": None},
    {"name": "Airtime/Data", "type": "expense", "icon": "\U0001f4f1",
     "color": "#FF5722", "budget_limit": None},
    {"name": "Church Offering", "type": "expense", "icon": "\u26ea",
     "color": "#795548", "budget_limit": None},
    # Income categories
    {"name": "Salary", "type": "income", "icon": "\U0001f4bc",
     "color": "#4CAF50", "budget_limit": None},
    {"name": "Business Income", "type": "income", "icon": "\U0001f4ca",
     "color": "#2196F3", "budget_limit": None},
    {"name": "Investment Returns", "type": "income", "icon": "\U0001f4c8",
     "color": "#FF9800", "budget_limit": None},
    {"name": "Other Income", "type": "income", "icon": "\U0001f4b5",
     "color": "#9E9E9E", "budget_limit": None},
]


async def seed_default_categories(db: AsyncSession) -> int:
    """Insert default Nigerian categories if they do not already exist.

    Returns the number of categories created.
    """
    created = 0
    for cat_data in DEFAULT_CATEGORIES:
        existing = await db.execute(
            select(Category).where(Category.name == cat_data["name"]).where(
                Category.user_id.is_(None)
            )
        )
        if existing.scalar_one_or_none() is None:
            db.add(Category(**cat_data, user_id=None))
            created += 1

    if created > 0:
        await db.commit()
    return created
