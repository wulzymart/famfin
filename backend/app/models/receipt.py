"""Receipt model for FamFin."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base


class Receipt(Base):
    """A scanned receipt with OCR data."""

    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    store_name: Mapped[str] = mapped_column(String(200), nullable=True)
    store_address: Mapped[str] = mapped_column(String(500), nullable=True)
    receipt_date: Mapped[date] = mapped_column(Date, nullable=True, index=True)
    subtotal: Mapped[float] = mapped_column(Float, nullable=True)
    tax: Mapped[float] = mapped_column(Float, nullable=True)
    total: Mapped[float] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="NGN", nullable=False)
    ocr_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    ocr_raw_text: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    receipt_items = relationship(
        "ReceiptItem", back_populates="receipt", lazy="selectin"
    )
    transaction = relationship(
        "Transaction", back_populates="receipt", lazy="selectin", uselist=False
    )

    def __repr__(self) -> str:
        return f"<Receipt(id={self.id}, store={self.store_name!r}, total={self.total})>"
