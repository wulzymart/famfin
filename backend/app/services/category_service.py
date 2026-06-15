"""Category service for FamFin."""

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryStats


async def get_categories(db: AsyncSession, user_id: int) -> list[Category]:
    """Return global categories (user_id=NULL) plus user's custom categories."""
    result = await db.execute(
        select(Category)
        .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
        .where(Category.is_active.is_(True))
        .order_by(Category.type, Category.name)
    )
    return list(result.scalars().all())


async def get_category(
    db: AsyncSession, category_id: int, user_id: int
) -> Category:
    """Fetch a single category by ID, checking global or user ownership."""
    result = await db.execute(
        select(Category)
        .where(Category.id == category_id)
        .where(Category.is_active.is_(True))
        .where(or_(Category.user_id.is_(None), Category.user_id == user_id))
    )
    category = result.scalar_one_or_none()
    if category is None:
        raise ValueError("Category not found")
    return category


async def create_category(
    db: AsyncSession, data: CategoryCreate, user_id: int
) -> Category:
    """Create a new custom category for the given user."""
    category = Category(**data.model_dump(), user_id=user_id)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def update_category(
    db: AsyncSession, category_id: int, data: CategoryUpdate, user_id: int
) -> Category:
    """Update a user's custom category. Global categories cannot be updated."""
    category = await get_category(db, category_id, user_id)
    if category.user_id is None:
        raise ValueError("Cannot modify a global category")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)
    await db.commit()
    await db.refresh(category)
    return category


async def delete_category(
    db: AsyncSession, category_id: int, user_id: int
) -> None:
    """Delete a user's custom category. Prevent deletion if transactions exist."""
    category = await get_category(db, category_id, user_id)
    if category.user_id is None:
        raise ValueError("Cannot delete a global category")

    tx_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.category_id == category_id
        )
    )
    if tx_result.scalar_one() > 0:
        raise ValueError(
            "Cannot delete category with existing transactions"
        )

    await db.delete(category)
    await db.commit()


async def get_category_stats(
    db: AsyncSession, category_id: int, user_id: int
) -> CategoryStats:
    """Return spending stats for a category."""
    category = await get_category(db, category_id, user_id)

    result = await db.execute(
        select(
            func.coalesce(func.sum(Transaction.amount), 0.0),
            func.count(Transaction.id),
        )
        .where(Transaction.category_id == category_id)
        .where(Transaction.user_id == user_id)
    )
    total_spent, transaction_count = result.one()

    budget_remaining = None
    if category.budget_limit is not None:
        budget_remaining = category.budget_limit - total_spent

    return CategoryStats(
        id=category.id,
        name=category.name,
        color=category.color,
        budget_limit=category.budget_limit,
        total_spent=float(total_spent),
        transaction_count=transaction_count,
        budget_remaining=budget_remaining,
    )
