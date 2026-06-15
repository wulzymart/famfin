"""Pydantic schemas for Budget model."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class BudgetBase(BaseModel):
    """Base schema with shared budget fields."""

    category_id: Optional[int] = Field(
        None, description="Linked category ID — NULL for overall budget"
    )
    name: str = Field(..., max_length=200, description="Budget name")
    amount: float = Field(..., gt=0, description="Budget amount — must be positive")
    period: Literal["weekly", "monthly", "yearly"] = Field(
        ..., description="Budget period"
    )
    start_date: date = Field(..., description="Budget start date")
    end_date: Optional[date] = Field(None, description="Budget end date (optional)")
    alert_threshold: float = Field(
        default=0.8,
        ge=0,
        le=1,
        description="Alert threshold as fraction of amount (0.0 to 1.0)",
    )


class BudgetCreate(BudgetBase):
    """Schema for creating a new budget."""
    pass


class BudgetUpdate(BaseModel):
    """Schema for updating a budget — all fields optional."""

    category_id: Optional[int] = Field(None, description="Linked category ID")
    name: Optional[str] = Field(None, max_length=200, description="Budget name")
    amount: Optional[float] = Field(None, gt=0, description="Budget amount")
    period: Optional[Literal["weekly", "monthly", "yearly"]] = Field(
        None, description="Budget period"
    )
    start_date: Optional[date] = Field(None, description="Budget start date")
    end_date: Optional[date] = Field(None, description="Budget end date")
    alert_threshold: Optional[float] = Field(
        None, ge=0, le=1, description="Alert threshold (0.0 to 1.0)"
    )

    model_config = ConfigDict(from_attributes=True)


class BudgetResponse(BaseModel):
    """Schema for budget data returned by the API."""

    id: int = Field(..., description="Unique budget ID")
    user_id: int = Field(..., description="Owner user ID")
    category_id: Optional[int] = Field(None, description="Linked category ID")
    name: str = Field(..., description="Budget name")
    amount: float = Field(..., description="Budget amount")
    period: str = Field(..., description="Budget period (weekly/monthly/yearly)")
    start_date: date = Field(..., description="Budget start date")
    end_date: Optional[date] = Field(None, description="Budget end date")
    alert_threshold: float = Field(
        default=0.8, description="Alert threshold (0.0 to 1.0)"
    )
    is_active: bool = Field(..., description="Whether the budget is active")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class BudgetStatus(BaseModel):
    """Schema for budget status including spending progress."""

    id: int = Field(..., description="Unique budget ID")
    user_id: int = Field(..., description="Owner user ID")
    category_id: Optional[int] = Field(None, description="Linked category ID")
    name: str = Field(..., description="Budget name")
    amount: float = Field(..., description="Budget amount")
    period: str = Field(..., description="Budget period")
    start_date: date = Field(..., description="Budget start date")
    end_date: Optional[date] = Field(None, description="Budget end date")
    alert_threshold: float = Field(..., description="Alert threshold")
    is_active: bool = Field(..., description="Whether the budget is active")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    spent: float = Field(..., description="Amount spent in current period")
    remaining: float = Field(..., description="Remaining budget")
    percent_used: float = Field(
        ..., description="Percentage of budget used (0.0 to 1.0+)"
    )

    model_config = ConfigDict(from_attributes=True)


class BudgetAlert(BaseModel):
    """Schema for a budget alert when spending reaches the threshold."""

    budget_id: int = Field(..., description="Budget ID triggering the alert")
    budget_name: str = Field(..., description="Budget name")
    amount: float = Field(..., description="Total budget amount")
    spent: float = Field(..., description="Amount spent so far")
    remaining: float = Field(..., description="Remaining budget")
    percent_used: float = Field(..., description="Fraction of budget used")
    alert_threshold: float = Field(..., description="Threshold that was breached")
    category_id: Optional[int] = Field(None, description="Linked category ID")

    model_config = ConfigDict(from_attributes=True)
