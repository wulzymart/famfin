"""Transaction service for FamFin."""

from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.transaction import (
    TransactionCreate,
    TransactionSummary,
    TransactionUpdate,
)


async def get_transactions(
    db: AsyncSession,
    user_id: int,
    date_from: date | None = None,
    date_to: date | None = None,
    category_id: int | None = None,
    type: str | None = None,
    source: str | None = None,
    page: int = 1,
    limit: int = 50,
) -> dict:
    """Return paginated transactions for a user with optional filters."""
    limit = min(limit, 100)

    query = select(Transaction).where(Transaction.user_id == user_id)
    count_query = select(func.count(Transaction.id)).where(
        Transaction.user_id == user_id
    )

    if date_from is not None:
        query = query.where(Transaction.date >= date_from)
        count_query = count_query.where(Transaction.date >= date_from)
    if date_to is not None:
        query = query.where(Transaction.date <= date_to)
        count_query = count_query.where(Transaction.date <= date_to)
    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)
        count_query = count_query.where(Transaction.category_id == category_id)
    if type is not None:
        query = query.where(Transaction.type == type)
        count_query = count_query.where(Transaction.type == type)
    if source is not None:
        query = query.where(Transaction.source == source)
        count_query = count_query.where(Transaction.source == source)

    offset = (page - 1) * limit
    query = (
        query.order_by(Transaction.date.desc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    transactions = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total = count_result.scalar_one()
    pages = (total + limit - 1) // limit if total > 0 else 1

    return {
        "items": transactions,
        "total": total,
        "page": page,
        "pages": pages,
    }


async def get_transaction(
    db: AsyncSession, transaction_id: int, user_id: int
) -> Transaction:
    """Fetch a single transaction by ID, ensuring user ownership."""
    result = await db.execute(
        select(Transaction)
        .where(Transaction.id == transaction_id)
        .where(Transaction.user_id == user_id)
    )
    transaction = result.scalar_one_or_none()
    if transaction is None:
        raise ValueError("Transaction not found")
    return transaction


async def create_transaction(
    db: AsyncSession, data: TransactionCreate, user_id: int
) -> Transaction:
    """Create a new transaction for the given user."""
    if data.category_id is not None:
        cat_result = await db.execute(
            select(Category)
            .where(Category.id == data.category_id)
            .where(
                or_(Category.user_id.is_(None), Category.user_id == user_id)
            )
        )
        if cat_result.scalar_one_or_none() is None:
            raise ValueError("Category not found")

    transaction = Transaction(**data.model_dump(), user_id=user_id)
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def update_transaction(
    db: AsyncSession,
    transaction_id: int,
    data: TransactionUpdate,
    user_id: int,
) -> Transaction:
    """Update an existing transaction."""
    transaction = await get_transaction(db, transaction_id, user_id)

    if data.category_id is not None:
        cat_result = await db.execute(
            select(Category)
            .where(Category.id == data.category_id)
            .where(
                or_(Category.user_id.is_(None), Category.user_id == user_id)
            )
        )
        if cat_result.scalar_one_or_none() is None:
            raise ValueError("Category not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(transaction, field, value)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def delete_transaction(
    db: AsyncSession, transaction_id: int, user_id: int
) -> None:
    """Delete a transaction by ID."""
    transaction = await get_transaction(db, transaction_id, user_id)
    await db.delete(transaction)
    await db.commit()


async def get_transaction_summary(
    db: AsyncSession,
    user_id: int,
    date_from: date | None = None,
    date_to: date | None = None,
) -> TransactionSummary:
    """Return aggregated transaction stats for a user over a date range."""
    income_query = select(func.coalesce(func.sum(Transaction.amount), 0.0)).where(
        Transaction.user_id == user_id,
        Transaction.type == "income",
    )
    expense_query = select(
        func.coalesce(func.sum(Transaction.amount), 0.0)
    ).where(
        Transaction.user_id == user_id,
        Transaction.type == "expense",
    )
    count_query = select(func.count(Transaction.id)).where(
        Transaction.user_id == user_id
    )

    if date_from is not None:
        income_query = income_query.where(Transaction.date >= date_from)
        expense_query = expense_query.where(Transaction.date >= date_from)
        count_query = count_query.where(Transaction.date >= date_from)
    if date_to is not None:
        income_query = income_query.where(Transaction.date <= date_to)
        expense_query = expense_query.where(Transaction.date <= date_to)
        count_query = count_query.where(Transaction.date <= date_to)

    total_income = (await db.execute(income_query)).scalar_one()
    total_expense = (await db.execute(expense_query)).scalar_one()
    transaction_count = (await db.execute(count_query)).scalar_one()

    return TransactionSummary(
        total_income=float(total_income),
        total_expense=float(total_expense),
        net=float(total_income) - float(total_expense),
        transaction_count=transaction_count,
    )
