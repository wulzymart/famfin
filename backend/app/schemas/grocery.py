"""Pydantic schemas for GroceryList, GroceryItem, and PriceHistory models."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class GroceryListBase(BaseModel):
    """Base schema with shared grocery list fields."""

    name: str = Field(
        ..., max_length=200, description="Name of the grocery list"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Optional list description"
    )


class GroceryListCreate(GroceryListBase):
    """Schema for creating a new grocery list."""
    pass


class GroceryListUpdate(BaseModel):
    """Schema for updating a grocery list — all fields optional."""

    name: Optional[str] = Field(None, max_length=200, description="List name")
    description: Optional[str] = Field(
        None, max_length=500, description="List description"
    )

    model_config = ConfigDict(from_attributes=True)


class GroceryListResponse(BaseModel):
    """Schema for grocery list data returned by the API."""

    id: int = Field(..., description="Unique grocery list ID")
    user_id: int = Field(..., description="Owner user ID")
    name: str = Field(..., description="List name")
    description: Optional[str] = Field(None, description="List description")
    is_active: bool = Field(..., description="Whether the list is active")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class GroceryItemBase(BaseModel):
    """Base schema with shared grocery item fields."""

    name: str = Field(..., max_length=200, description="Item name")
    quantity: float = Field(default=1, description="Quantity to purchase")
    unit: Optional[str] = Field(
        None, max_length=50, description="Unit of measure (e.g. kg, pcs, litre)"
    )
    estimated_price: Optional[float] = Field(
        None, gt=0, description="Estimated price per unit"
    )
    category_id: Optional[int] = Field(None, description="Linked category ID")


class GroceryItemCreate(GroceryItemBase):
    """Schema for creating a new grocery item."""
    pass


class GroceryItemUpdate(BaseModel):
    """Schema for updating a grocery item — all fields optional."""

    name: Optional[str] = Field(None, max_length=200, description="Item name")
    quantity: Optional[float] = Field(None, description="Quantity")
    unit: Optional[str] = Field(None, max_length=50, description="Unit of measure")
    estimated_price: Optional[float] = Field(
        None, gt=0, description="Estimated price"
    )
    category_id: Optional[int] = Field(None, description="Linked category ID")
    is_purchased: Optional[bool] = Field(None, description="Purchase status")
    actual_price: Optional[float] = Field(
        None, gt=0, description="Actual price paid per unit"
    )

    model_config = ConfigDict(from_attributes=True)


class GroceryItemResponse(BaseModel):
    """Schema for grocery item data returned by the API."""

    id: int = Field(..., description="Unique grocery item ID")
    list_id: int = Field(..., description="Parent grocery list ID")
    name: str = Field(..., description="Item name")
    quantity: float = Field(default=1, description="Quantity")
    unit: Optional[str] = Field(None, description="Unit of measure")
    estimated_price: Optional[float] = Field(None, description="Estimated price")
    category_id: Optional[int] = Field(None, description="Linked category ID")
    is_purchased: bool = Field(..., description="Whether the item has been purchased")
    purchased_date: Optional[date] = Field(
        None, description="Date the item was purchased"
    )
    actual_price: Optional[float] = Field(None, description="Actual price paid")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class PriceHistoryResponse(BaseModel):
    """Schema for price history entry returned by the API."""

    id: int = Field(..., description="Unique price history ID")
    item_name: str = Field(..., description="Grocery item name")
    store_name: Optional[str] = Field(None, description="Store where price was seen")
    price: float = Field(..., description="Price recorded")
    quantity: float = Field(default=1, description="Quantity at this price")
    unit: Optional[str] = Field(None, description="Unit of measure")
    date: date = Field(..., description="Date of the price record")

    model_config = ConfigDict(from_attributes=True)
