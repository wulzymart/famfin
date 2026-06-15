"""Transactions router for FamFin."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Literal

from app.database import get_db
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionResponse,
    TransactionSummary,
    TransactionUpdate,
)
from app.services.transaction_service import (
    create_transaction,
    delete_transaction,
    get_transaction,
    get_transaction_summary,
    get_transactions,
    update_transaction,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/", response_model=dict)
async def list_transactions(
    date_from: Optional[date] = Query(None, description="Filter start date"),
    date_to: Optional[date] = Query(None, description="Filter end date"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    type: Optional[Literal["income", "expense"]] = Query(
        None, description="Filter by type"
    ),
    source: Optional[Literal["manual", "receipt", "telegram", "import"]] = Query(
        None, description="Filter by source"
    ),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List transactions with filtering and pagination."""
    result = await get_transactions(
        db,
        current_user.id,
        date_from=date_from,
        date_to=date_to,
        category_id=category_id,
        type=type,
        source=source,
        page=page,
        limit=limit,
    )
    result["items"] = [
        TransactionResponse.model_validate(t) for t in result["items"]
    ]
    return result


@router.post("/", response_model=TransactionResponse, status_code=201)
async def add_transaction(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new transaction."""
    try:
        return await create_transaction(db, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def read_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single transaction by ID."""
    try:
        return await get_transaction(db, transaction_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.put("/{transaction_id}", response_model=TransactionResponse)
async def edit_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing transaction."""
    try:
        return await update_transaction(
            db, transaction_id, data, current_user.id
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.delete("/{transaction_id}", status_code=204)
async def remove_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a transaction."""
    try:
        await delete_transaction(db, transaction_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.get("/summary/stats", response_model=TransactionSummary)
async def transaction_summary(
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get aggregated transaction summary for a period."""
    return await get_transaction_summary(
        db, current_user.id, date_from=date_from, date_to=date_to
    )
