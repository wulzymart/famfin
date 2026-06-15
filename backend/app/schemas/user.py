"""Pydantic schemas for User model."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserBase(BaseModel):
    """Base schema with shared user fields."""

    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username for login",
    )
    email: EmailStr = Field(
        ...,
        max_length=255,
        description="User email address",
    )
    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Display name shown in UI",
    )


class UserCreate(UserBase):
    """Schema for registering a new user."""

    password: str = Field(
        ...,
        min_length=8,
        max_length=255,
        description="Password — minimum 8 characters",
    )


class UserUpdate(BaseModel):
    """Schema for updating an existing user — all fields optional."""

    username: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50,
        description="Unique username for login",
    )
    email: Optional[EmailStr] = Field(
        None,
        max_length=255,
        description="User email address",
    )
    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Display name shown in UI",
    )
    password: Optional[str] = Field(
        None,
        min_length=8,
        max_length=255,
        description="New password — minimum 8 characters",
    )

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    """Schema for user data returned by the API — excludes sensitive fields."""

    id: int = Field(..., description="Unique user ID")
    username: str = Field(..., description="Unique username")
    email: EmailStr = Field(..., description="User email address")
    display_name: Optional[str] = Field(None, description="Display name shown in UI")
    telegram_id: Optional[int] = Field(None, description="Telegram user ID")
    telegram_username: Optional[str] = Field(None, description="Telegram username")
    role: str = Field(..., description="User role (user, admin)")
    is_active: bool = Field(..., description="Whether the account is active")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """Schema for user login."""

    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class Token(BaseModel):
    """Schema for JWT token response."""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")


class TokenData(BaseModel):
    """Schema for data stored inside a JWT token."""

    username: Optional[str] = Field(None, description="Username from token")
