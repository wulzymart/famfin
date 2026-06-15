"""Pydantic schemas for Transaction model."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class TransactionBase(BaseModel):
    """Base schema with shared transaction fields."""

    category_id: Optional[int] = Field(
        None, description="Linked category ID"
    )
    type: Literal["income", "expense"] = Field(
        ..., description="Transaction type — income or expense"
    )
    amount: float = Field(
        ..., gt=0, description="Transaction amount — must be positive"
    )
    description: Optional[str] = Field(
        None, max_length=500, description="Short description of the transaction"
    )
    date: date = Field(..., description="Date of the transaction")
    source: Literal["manual", "receipt", "telegram", "import"] = Field(
        default="manual", description="How the transaction was recorded"
    )
    notes: Optional[str] = Field(
        None, max_length=1000, description="Additional notes or context"
    )


class TransactionCreate(TransactionBase):
    """Schema for creating a new transaction."""
    pass


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction — all fields optional."""

    category_id: Optional[int] = Field(None, description="Linked category ID")
    type: Optional[Literal["income", "expense"]] = Field(
        None, description="Transaction type"
    )
    amount: Optional[float] = Field(None, gt=0, description="Transaction amount")
    description: Optional[str] = Field(None, max_length=500, description="Description")
    date: Optional[date] = Field(None, description="Transaction date")
    source: Optional[Literal["manual", "receipt", "telegram", "import"]] = Field(
        None, description="Transaction source"
    )
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")

    model_config = ConfigDict(from_attributes=True)


class TransactionResponse(BaseModel):
    """Schema for transaction data returned by the API."""

    id: int = Field(..., description="Unique transaction ID")
    user_id: int = Field(..., description="Owner user ID")
    category_id: Optional[int] = Field(None, description="Linked category ID")
    type: str = Field(..., description="Transaction type (income/expense)")
    amount: float = Field(..., description="Transaction amount")
    description: Optional[str] = Field(None, description="Description")
    date: date = Field(..., description="Transaction date")
    source: str = Field(..., description="Transaction source")
    receipt_id: Optional[int] = Field(None, description="Linked receipt ID")
    notes: Optional[str] = Field(None, description="Additional notes")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class TransactionSummary(BaseModel):
    """Schema for aggregated transaction summary."""

    total_income: float = Field(..., description="Sum of income in period")
    total_expense: float = Field(..., description="Sum of expenses in period")
    net: float = Field(..., description="Net (income minus expense)")
    transaction_count: int = Field(..., description="Total number of transactions")

    model_config = ConfigDict(from_attributes=True)
