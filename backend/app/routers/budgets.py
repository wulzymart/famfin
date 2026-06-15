"""Budgets router for FamFin."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetResponse,
    BudgetStatus,
    BudgetUpdate,
)
from app.services.budget_service import (
    create_budget,
    delete_budget,
    get_budget,
    get_budgets,
    get_budget_status,
    update_budget,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.get("/", response_model=list[BudgetResponse])
async def list_budgets(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all budgets for the current user."""
    return await get_budgets(db, current_user.id)


@router.post("/", response_model=BudgetResponse, status_code=201)
async def add_budget(
    data: BudgetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new budget."""
    return await create_budget(db, data, current_user.id)


@router.get("/{budget_id}", response_model=BudgetResponse)
async def read_budget(
    budget_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single budget by ID."""
    try:
        return await get_budget(db, budget_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.put("/{budget_id}", response_model=BudgetResponse)
async def edit_budget(
    budget_id: int,
    data: BudgetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing budget."""
    try:
        return await update_budget(db, budget_id, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.delete("/{budget_id}", status_code=204)
async def remove_budget(
    budget_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a budget."""
    try:
        await delete_budget(db, budget_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.get("/status/all", response_model=list[BudgetStatus])
async def budget_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get budget vs actual spending status for all active budgets."""
    return await get_budget_status(db, current_user.id)
