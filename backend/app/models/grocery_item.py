"""GroceryItem model for FamFin."""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class GroceryItem(Base):
    """A single item on a grocery list."""

    __tablename__ = "grocery_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    list_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("grocery_lists.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=1, nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=True)
    estimated_price: Mapped[float] = mapped_column(Float, nullable=True)
    actual_price: Mapped[float] = mapped_column(Float, nullable=True)
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    is_purchased: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    purchased_date: Mapped[date] = mapped_column(Date, nullable=True)
    notes: Mapped[str] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    grocery_list = relationship("GroceryList", back_populates="grocery_items", lazy="selectin")
    category = relationship("Category", back_populates="grocery_items", lazy="selectin")

    def __repr__(self) -> str:
        return f"<GroceryItem(id={self.id}, name={self.name!r}, purchased={self.is_purchased})>"
