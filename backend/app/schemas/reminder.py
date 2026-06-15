"""Pydantic schemas for Reminder model."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class ReminderBase(BaseModel):
    """Base schema with shared reminder fields."""

    type: Literal["bill", "budget_alert", "custom"] = Field(
        ..., description="Reminder type"
    )
    title: str = Field(..., max_length=200, description="Reminder title")
    message: Optional[str] = Field(
        None, message="Reminder message body"
    )
    schedule: str = Field(
        ...,
        max_length=100,
        description="Schedule expression (cron-like or ISO interval)",
    )
    telegram_chat_id: Optional[int] = Field(
        None, description="Telegram chat ID for delivery"
    )


class ReminderCreate(ReminderBase):
    """Schema for creating a new reminder."""
    pass


class ReminderUpdate(BaseModel):
    """Schema for updating a reminder — all fields optional."""

    type: Optional[Literal["bill", "budget_alert", "custom"]] = Field(
        None, description="Reminder type"
    )
    title: Optional[str] = Field(None, max_length=200, description="Reminder title")
    message: Optional[str] = Field(None, description="Reminder message body")
    schedule: Optional[str] = Field(
        None, max_length=100, description="Schedule expression"
    )
    telegram_chat_id: Optional[int] = Field(
        None, description="Telegram chat ID"
    )

    model_config = ConfigDict(from_attributes=True)


class ReminderResponse(BaseModel):
    """Schema for reminder data returned by the API."""

    id: int = Field(..., description="Unique reminder ID")
    user_id: int = Field(..., description="Owner user ID")
    type: str = Field(..., description="Reminder type")
    title: str = Field(..., description="Reminder title")
    message: Optional[str] = Field(None, description="Reminder message body")
    schedule: str = Field(..., description="Schedule expression")
    telegram_chat_id: Optional[int] = Field(
        None, description="Telegram chat ID"
    )
    is_active: bool = Field(..., description="Whether the reminder is active")
    last_sent: Optional[datetime] = Field(
        None, description="Last time the reminder was sent"
    )
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)
