"""PriceHistory model for FamFin."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class PriceHistory(Base):
    """Historical price record for grocery items across stores."""

    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    store_name: Mapped[str] = mapped_column(String(200), nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=1, nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    receipt_item_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("receipt_items.id", ondelete="SET NULL"), nullable=True, index=True
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    # Navigation helpers (optional — PriceHistory is primarily a write-only audit log)
    user = relationship("User", back_populates="price_history", lazy="selectin")
    receipt_item = relationship("ReceiptItem", back_populates="price_history", lazy="selectin")

    def __repr__(self) -> str:
        return f"<PriceHistory(id={self.id}, item={self.item_name!r}, price={self.price})>"
