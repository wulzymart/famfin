"""Pydantic schemas for Category model."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class CategoryBase(BaseModel):
    """Base schema with shared category fields."""

    name: str = Field(
        ...,
        max_length=100,
        description="Category name (e.g. Groceries, Rent)",
    )
    type: Literal["income", "expense"] = Field(
        ...,
        description="Category type — income or expense",
    )
    icon: Optional[str] = Field(
        None,
        max_length=50,
        description="Icon identifier for UI display",
    )
    color: Optional[str] = Field(
        None,
        max_length=7,
        description="Hex color code (e.g. #FF5733) for UI display",
    )
    budget_limit: Optional[float] = Field(
        None,
        gt=0,
        description="Optional spending limit for this category",
    )


class CategoryCreate(CategoryBase):
    """Schema for creating a new category."""
    pass


class CategoryUpdate(BaseModel):
    """Schema for updating a category — all fields optional."""

    name: Optional[str] = Field(None, max_length=100, description="Category name")
    type: Optional[Literal["income", "expense"]] = Field(
        None, description="Category type"
    )
    icon: Optional[str] = Field(None, max_length=50, description="Icon identifier")
    color: Optional[str] = Field(None, max_length=7, description="Hex color code")
    budget_limit: Optional[float] = Field(None, gt=0, description="Spending limit")

    model_config = ConfigDict(from_attributes=True)


class CategoryResponse(BaseModel):
    """Schema for category data returned by the API."""

    id: int = Field(..., description="Unique category ID")
    user_id: Optional[int] = Field(
        None, description="Owner user ID — NULL for global categories"
    )
    name: str = Field(..., description="Category name")
    type: str = Field(..., description="Category type (income/expense)")
    icon: Optional[str] = Field(None, description="Icon identifier")
    color: Optional[str] = Field(None, description="Hex color code")
    budget_limit: Optional[float] = Field(None, description="Spending limit")
    is_active: bool = Field(..., description="Whether the category is active")
    created_at: datetime = Field(..., description="Creation timestamp")

    model_config = ConfigDict(from_attributes=True)


class CategoryStats(BaseModel):
    """Schema for category spending statistics."""

    id: int = Field(..., description="Unique category ID")
    name: str = Field(..., description="Category name")
    color: Optional[str] = Field(None, description="Hex color code")
    budget_limit: Optional[float] = Field(None, description="Spending limit")
    total_spent: float = Field(..., description="Total amount spent in period")
    transaction_count: int = Field(..., description="Number of transactions")
    budget_remaining: Optional[float] = Field(
        None, description="Remaining budget (NULL if no limit)"
    )

    model_config = ConfigDict(from_attributes=True)
