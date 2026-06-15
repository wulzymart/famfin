"""Grocery list and item service for FamFin."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.grocery_item import GroceryItem
from app.models.grocery_list import GroceryList
from app.models.price_history import PriceHistory
from app.schemas.grocery import (
    GroceryItemCreate,
    GroceryItemUpdate,
    GroceryListCreate,
    GroceryListUpdate,
)


async def get_grocery_lists(
    db: AsyncSession, user_id: int
) -> list[GroceryList]:
    """Return all grocery lists for a user, most recently updated first."""
    result = await db.execute(
        select(GroceryList)
        .where(GroceryList.user_id == user_id)
        .order_by(GroceryList.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_grocery_list(
    db: AsyncSession, list_id: int, user_id: int
) -> GroceryList:
    """Fetch a single grocery list with items, ensuring user ownership."""
    result = await db.execute(
        select(GroceryList)
        .where(GroceryList.id == list_id)
        .where(GroceryList.user_id == user_id)
    )
    grocery_list = result.scalar_one_or_none()
    if grocery_list is None:
        raise ValueError("Grocery list not found")
    return grocery_list


async def create_grocery_list(
    db: AsyncSession, data: GroceryListCreate, user_id: int
) -> GroceryList:
    """Create a new grocery list for the given user."""
    grocery_list = GroceryList(**data.model_dump(), user_id=user_id)
    db.add(grocery_list)
    await db.commit()
    await db.refresh(grocery_list)
    return grocery_list


async def update_grocery_list(
    db: AsyncSession, list_id: int, data: GroceryListUpdate, user_id: int
) -> GroceryList:
    """Update an existing grocery list."""
    grocery_list = await get_grocery_list(db, list_id, user_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grocery_list, field, value)
    await db.commit()
    await db.refresh(grocery_list)
    return grocery_list


async def delete_grocery_list(
    db: AsyncSession, list_id: int, user_id: int
) -> None:
    """Delete a grocery list and its items (cascade)."""
    grocery_list = await get_grocery_list(db, list_id, user_id)
    await db.delete(grocery_list)
    await db.commit()


async def add_grocery_item(
    db: AsyncSession, list_id: int, data: GroceryItemCreate, user_id: int
) -> GroceryItem:
    """Add a new item to a grocery list."""
    grocery_list = await get_grocery_list(db, list_id, user_id)
    item = GroceryItem(**data.model_dump(), list_id=grocery_list.id)
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def update_grocery_item(
    db: AsyncSession, item_id: int, data: GroceryItemUpdate, user_id: int
) -> GroceryItem:
    """Update a grocery item, ensuring ownership via parent list."""
    item = await _get_grocery_item_with_ownership(db, item_id, user_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


async def delete_grocery_item(
    db: AsyncSession, item_id: int, user_id: int
) -> None:
    """Delete a grocery item, ensuring ownership via parent list."""
    item = await _get_grocery_item_with_ownership(db, item_id, user_id)
    await db.delete(item)
    await db.commit()


async def mark_item_purchased(
    db: AsyncSession,
    item_id: int,
    actual_price: float,
    user_id: int,
) -> GroceryItem:
    """Mark an item as purchased, record actual price and create price history."""
    item = await _get_grocery_item_with_ownership(db, item_id, user_id)

    item.actual_price = actual_price
    item.is_purchased = True
    item.purchased_date = date.today()

    price_entry = PriceHistory(
        item_name=item.name,
        store_name=None,
        price=actual_price,
        quantity=item.quantity,
        unit=item.unit,
        date=date.today(),
        receipt_item_id=None,
        user_id=user_id,
    )
    db.add(price_entry)

    await db.commit()
    await db.refresh(item)
    return item


async def get_price_history(
    db: AsyncSession,
    item_name: str,
    user_id: int,
    limit: int = 50,
) -> list[PriceHistory]:
    """Return price history for a specific item name, newest first."""
    result = await db.execute(
        select(PriceHistory)
        .where(PriceHistory.item_name == item_name)
        .where(PriceHistory.user_id == user_id)
        .order_by(PriceHistory.date.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def _get_grocery_item_with_ownership(
    db: AsyncSession, item_id: int, user_id: int
) -> GroceryItem:
    """Fetch a grocery item ensuring the parent list belongs to the user."""
    result = await db.execute(
        select(GroceryItem)
        .join(GroceryList, GroceryItem.list_id == GroceryList.id)
        .where(GroceryItem.id == item_id)
        .where(GroceryList.user_id == user_id)
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise ValueError("Grocery item not found")
    return item
