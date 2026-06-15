"""User model for FamFin."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    """Represents a FamFin user account."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=True)
    telegram_id: Mapped[int] = mapped_column(
        Integer, unique=True, nullable=True, index=True
    )
    telegram_username: Mapped[str] = mapped_column(String(100), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="user", nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships — back_populates for bidirectional consistency
    transactions = relationship(
        "Transaction", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
    receipts = relationship(
        "Receipt", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
    grocery_lists = relationship(
        "GroceryList", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
    budgets = relationship(
        "Budget", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
    reminders = relationship(
        "Reminder", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )
    price_history = relationship(
        "PriceHistory", back_populates="user", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username!r}, role={self.role!r})>"
