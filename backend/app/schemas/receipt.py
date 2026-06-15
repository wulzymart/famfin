"""Pydantic schemas for Receipt and ReceiptItem models."""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Literal


class ReceiptUpload(BaseModel):
    """Schema for receipt file upload — metadata sent after image upload."""

    store_name: Optional[str] = Field(
        None, max_length=200, description="Store name if known before OCR"
    )
    receipt_date: Optional[date] = Field(
        None, description="Receipt date if known before OCR"
    )


class ReceiptResponse(BaseModel):
    """Schema for receipt data returned by the API."""

    id: int = Field(..., description="Unique receipt ID")
    user_id: int = Field(..., description="Owner user ID")
    image_path: str = Field(..., description="Path to stored receipt image")
    store_name: Optional[str] = Field(None, description="Detected store name")
    store_address: Optional[str] = Field(None, description="Detected store address")
    receipt_date: Optional[date] = Field(None, description="Date on receipt")
    subtotal: Optional[float] = Field(None, description="Receipt subtotal before tax")
    tax: Optional[float] = Field(None, description="Tax amount")
    total: Optional[float] = Field(None, description="Receipt total amount")
    currency: str = Field(default="NGN", description="Currency code (default NGN)")
    ocr_confidence: Optional[float] = Field(
        None, description="OCR confidence score (0.0 to 1.0)"
    )
    status: Literal["pending", "processing", "completed", "failed"] = Field(
        default="pending", description="OCR processing status"
    )
    created_at: datetime = Field(..., description="Upload timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class ReceiptItemResponse(BaseModel):
    """Schema for a single receipt line item returned by the API."""

    id: int = Field(..., description="Unique receipt item ID")
    receipt_id: int = Field(..., description="Parent receipt ID")
    name: str = Field(..., description="Line item name")
    quantity: float = Field(default=1, description="Quantity purchased")
    unit_price: Optional[float] = Field(None, description="Price per unit")
    total_price: Optional[float] = Field(None, description="Total line item price")
    category_id: Optional[int] = Field(None, description="Assigned category ID")
    is_grocery: bool = Field(
        default=False, description="Whether this is a grocery item"
    )

    model_config = ConfigDict(from_attributes=True)


class ReceiptDetailResponse(ReceiptResponse):
    """Schema for receipt detail — includes line items."""

    items: List[ReceiptItemResponse] = Field(
        default_factory=list, description="Receipt line items"
    )

    model_config = ConfigDict(from_attributes=True)


class ReceiptUpdate(BaseModel):
    """Schema for updating receipt data — manual OCR correction."""

    store_name: Optional[str] = Field(None, max_length=200, description="Store name")
    store_address: Optional[str] = Field(None, max_length=500, description="Store address")
    receipt_date: Optional[date] = Field(None, description="Receipt date")
    subtotal: Optional[float] = Field(None, ge=0, description="Receipt subtotal")
    tax: Optional[float] = Field(None, ge=0, description="Tax amount")
    total: Optional[float] = Field(None, ge=0, description="Receipt total")
    currency: Optional[str] = Field(None, max_length=10, description="Currency code")
    ocr_confidence: Optional[float] = Field(None, ge=0, le=1, description="OCR confidence")
    ocr_raw_text: Optional[str] = Field(None, description="Raw OCR text")
    status: Optional[Literal["pending", "processing", "completed", "failed"]] = Field(
        None, description="OCR processing status"
    )
