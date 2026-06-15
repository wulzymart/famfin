"""Budget service for FamFin."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.budget import Budget
from app.models.transaction import Transaction
from app.schemas.budget import BudgetAlert, BudgetCreate, BudgetStatus, BudgetUpdate


async def get_budgets(db: AsyncSession, user_id: int) -> list[Budget]:
    """Return all budgets for a user."""
    result = await db.execute(
        select(Budget)
        .where(Budget.user_id == user_id)
        .order_by(Budget.created_at.desc())
    )
    return list(result.scalars().all())


async def get_budget(db: AsyncSession, budget_id: int, user_id: int) -> Budget:
    """Fetch a single budget by ID, ensuring user ownership."""
    result = await db.execute(
        select(Budget)
        .where(Budget.id == budget_id)
        .where(Budget.user_id == user_id)
    )
    budget = result.scalar_one_or_none()
    if budget is None:
        raise ValueError("Budget not found")
    return budget


async def create_budget(
    db: AsyncSession, data: BudgetCreate, user_id: int
) -> Budget:
    """Create a new budget for the given user."""
    budget = Budget(**data.model_dump(), user_id=user_id)
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


async def update_budget(
    db: AsyncSession,
    budget_id: int,
    data: BudgetUpdate,
    user_id: int,
) -> Budget:
    """Update an existing budget."""
    budget = await get_budget(db, budget_id, user_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(budget, field, value)
    await db.commit()
    await db.refresh(budget)
    return budget


async def delete_budget(
    db: AsyncSession, budget_id: int, user_id: int
) -> None:
    """Delete a budget by ID."""
    budget = await get_budget(db, budget_id, user_id)
    await db.delete(budget)
    await db.commit()


async def get_budget_status(
    db: AsyncSession, user_id: int
) -> list[BudgetStatus]:
    """Return spending progress for all active budgets of a user."""
    budgets = await get_budgets(db, user_id)
    statuses: list[BudgetStatus] = []

    for budget in budgets:
        spent = await _calculate_spent(db, budget)
        remaining = budget.amount - spent
        percent_used = spent / budget.amount if budget.amount > 0 else 0.0

        statuses.append(
            BudgetStatus(
                id=budget.id,
                user_id=budget.user_id,
                category_id=budget.category_id,
                name=budget.name,
                amount=budget.amount,
                period=budget.period,
                start_date=budget.start_date,
                end_date=budget.end_date,
                alert_threshold=budget.alert_threshold,
                is_active=budget.is_active,
                created_at=budget.created_at,
                updated_at=budget.updated_at,
                spent=spent,
                remaining=remaining,
                percent_used=percent_used,
            )
        )

    return statuses


async def check_budget_alerts(
    db: AsyncSession, user_id: int
) -> list[BudgetAlert]:
    """Find budgets where spending has reached or exceeded the alert threshold."""
    statuses = await get_budget_status(db, user_id)
    alerts: list[BudgetAlert] = []

    for status in statuses:
        if not status.is_active:
            continue
        if status.percent_used >= status.alert_threshold:
            alerts.append(
                BudgetAlert(
                    budget_id=status.id,
                    budget_name=status.name,
                    amount=status.amount,
                    spent=status.spent,
                    remaining=status.remaining,
                    percent_used=status.percent_used,
                    alert_threshold=status.alert_threshold,
                    category_id=status.category_id,
                )
            )

    return alerts


async def _calculate_spent(db: AsyncSession, budget: Budget) -> float:
    """Calculate total expense spending for a budget within its date range."""
    query = select(
        func.coalesce(func.sum(Transaction.amount), 0.0)
    ).where(
        Transaction.user_id == budget.user_id,
        Transaction.type == "expense",
        Transaction.date >= budget.start_date,
    )

    if budget.category_id is not None:
        query = query.where(Transaction.category_id == budget.category_id)

    if budget.end_date is not None:
        query = query.where(Transaction.date <= budget.end_date)

    result = await db.execute(query)
    return float(result.scalar_one())
