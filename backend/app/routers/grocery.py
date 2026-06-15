"""Grocery lists router for FamFin."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.grocery import (
    GroceryItemCreate,
    GroceryItemResponse,
    GroceryItemUpdate,
    GroceryListCreate,
    GroceryListResponse,
    GroceryListUpdate,
    PriceHistoryResponse,
)
from app.services.grocery_service import (
    add_grocery_item,
    create_grocery_list,
    delete_grocery_item,
    delete_grocery_list,
    get_grocery_list,
    get_grocery_lists,
    get_price_history,
    mark_item_purchased,
    update_grocery_item,
    update_grocery_list,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/grocery", tags=["grocery"])


@router.get("/lists", response_model=list[GroceryListResponse])
async def list_grocery_lists(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all grocery lists for the current user."""
    return await get_grocery_lists(db, current_user.id)


@router.post("/lists", response_model=GroceryListResponse, status_code=201)
async def create_list(
    data: GroceryListCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new grocery list."""
    return await create_grocery_list(db, data, current_user.id)


@router.get("/lists/{list_id}", response_model=GroceryListResponse)
async def read_grocery_list(
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single grocery list with its items."""
    try:
        return await get_grocery_list(db, list_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.put("/lists/{list_id}", response_model=GroceryListResponse)
async def edit_grocery_list(
    list_id: int,
    data: GroceryListUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a grocery list."""
    try:
        return await update_grocery_list(db, list_id, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.delete("/lists/{list_id}", status_code=204)
async def remove_grocery_list(
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a grocery list and all its items."""
    try:
        await delete_grocery_list(db, list_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.post(
    "/lists/{list_id}/items", response_model=GroceryItemResponse, status_code=201
)
async def add_item(
    list_id: int,
    data: GroceryItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add an item to a grocery list."""
    try:
        return await add_grocery_item(db, list_id, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.put("/items/{item_id}", response_model=GroceryItemResponse)
async def edit_grocery_item(
    item_id: int,
    data: GroceryItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a grocery item."""
    try:
        return await update_grocery_item(db, item_id, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.delete("/items/{item_id}", status_code=204)
async def remove_grocery_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a grocery item."""
    try:
        await delete_grocery_item(db, item_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.post("/items/{item_id}/purchase", response_model=GroceryItemResponse)
async def purchase_item(
    item_id: int,
    actual_price: float = Query(..., gt=0, description="Actual price paid per unit"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark a grocery item as purchased and record the actual price."""
    try:
        return await mark_item_purchased(
            db, item_id, actual_price, current_user.id
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.get("/price-history", response_model=list[PriceHistoryResponse])
async def price_history(
    item_name: str = Query(..., description="Item name to look up"),
    limit: int = Query(50, ge=1, le=200, description="Max records to return"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get price history for a specific grocery item."""
    return await get_price_history(db, item_name, current_user.id, limit=limit)
