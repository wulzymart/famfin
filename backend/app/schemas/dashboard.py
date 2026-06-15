"""Pydantic schemas for Dashboard responses."""

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class DashboardSummary(BaseModel):
    """Schema for high-level dashboard financial summary."""

    period: Literal["weekly", "monthly", "yearly", "custom"] = Field(
        ..., description="Summary period"
    )
    total_income: float = Field(..., description="Total income in period")
    total_expense: float = Field(..., description="Total expenses in period")
    net_savings: float = Field(..., description="Net savings (income minus expense)")
    savings_rate: float = Field(
        ..., ge=0, le=1, description="Savings rate as fraction (0.0 to 1.0)"
    )
    transaction_count: int = Field(
        ..., description="Total number of transactions in period"
    )

    model_config = ConfigDict(from_attributes=True)


class CategoryBreakdownItem(BaseModel):
    """Schema for spending breakdown per category."""

    category_id: int = Field(..., description="Category ID")
    category_name: str = Field(..., description="Category name")
    category_color: Optional[str] = Field(None, description="Hex color code for charts")
    total: float = Field(..., description="Total spent in this category")
    percentage: float = Field(
        ..., ge=0, le=100, description="Percentage of total spending"
    )
    count: int = Field(..., description="Number of transactions in category")

    model_config = ConfigDict(from_attributes=True)


class TrendItem(BaseModel):
    """Schema for a single data point in spending trends."""

    date: date = Field(..., description="Date of this data point")
    income: float = Field(..., description="Income on this date")
    expense: float = Field(..., description="Expenses on this date")

    model_config = ConfigDict(from_attributes=True)


class SavingsSuggestion(BaseModel):
    """Schema for AI-generated savings suggestions."""

    message: str = Field(..., description="Suggestion text for the user")
    category: Optional[str] = Field(
        None, description="Related category name, if applicable"
    )
    potential_savings: Optional[float] = Field(
        None, description="Estimated potential savings in NGN"
    )

    model_config = ConfigDict(from_attributes=True)


class DashboardResponse(BaseModel):
    """Schema for the complete dashboard response."""

    summary: DashboardSummary = Field(..., description="Financial summary")
    categories: List[CategoryBreakdownItem] = Field(
        default_factory=list, description="Spending breakdown by category"
    )
    trends: List[TrendItem] = Field(
        default_factory=list, description="Daily income/expense trend data"
    )
    suggestions: List[SavingsSuggestion] = Field(
        default_factory=list, description="AI-generated savings suggestions"
    )

    model_config = ConfigDict(from_attributes=True)
