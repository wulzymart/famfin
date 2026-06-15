"""Receipts router for FamFin — upload, CRUD, reprocess, and image serving."""

from datetime import date
from pathlib import Path
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Literal

from app.database import get_db
from app.models.user import User
from app.schemas.receipt import (
    ReceiptDetailResponse,
    ReceiptResponse,
    ReceiptUpdate,
)
from app.services.receipt_service import (
    MAX_FILE_SIZE,
    ReceiptFileError,
    ReceiptNotFoundError,
    delete_receipt,
    get_receipt,
    get_receipts,
    preprocess_image,
    update_receipt,
    upload_receipt,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/receipts", tags=["receipts"])


@router.post("/upload", response_model=ReceiptResponse, status_code=201)
async def upload_receipt_endpoint(
    file: UploadFile = File(..., description="Receipt image (JPEG/PNG, max 10 MB)"),
    store_name: Optional[str] = Query(None, max_length=200, description="Store name if known"),
    receipt_date: Optional[date] = Query(None, description="Receipt date if known"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a receipt image for OCR processing.

    Accepts JPEG or PNG images up to 10 MB. The image is stored
    and a Receipt record is created with status 'pending'.
    """
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE // (1024 * 1024)} MB",
        )

    try:
        receipt = await upload_receipt(
            db,
            current_user.id,
            content,
            file.content_type or "application/octet-stream",
            file.filename or "upload",
        )
    except ReceiptFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    if store_name:
        receipt.store_name = store_name
    if receipt_date:
        receipt.receipt_date = receipt_date

    await db.commit()
    await db.refresh(receipt)
    return receipt


@router.get("/", response_model=dict)
async def list_receipts(
    status: Optional[Literal["pending", "processing", "completed", "failed"]] = Query(
        None, description="Filter by OCR status"
    ),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List receipts with optional status filter and pagination."""
    result = await get_receipts(
        db,
        current_user.id,
        status=status,
        page=page,
        limit=limit,
    )
    result["items"] = [ReceiptResponse.model_validate(r) for r in result["items"]]
    return result


@router.get("/{receipt_id}", response_model=ReceiptDetailResponse)
async def get_receipt_detail(
    receipt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single receipt with extracted line items."""
    try:
        receipt = await get_receipt(db, receipt_id, current_user.id)
    except ReceiptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )
    return ReceiptDetailResponse.model_validate(receipt)


@router.put("/{receipt_id}", response_model=ReceiptResponse)
async def edit_receipt(
    receipt_id: int,
    data: ReceiptUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update receipt data (e.g., correct OCR errors manually)."""
    try:
        receipt = await update_receipt(
            db, receipt_id, data.model_dump(exclude_unset=True), current_user.id
        )
    except ReceiptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )
    return receipt


@router.delete("/{receipt_id}", status_code=204)
async def remove_receipt(
    receipt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a receipt and its associated image file."""
    try:
        await delete_receipt(db, receipt_id, current_user.id)
    except ReceiptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )


@router.post("/{receipt_id}/reprocess", response_model=ReceiptResponse)
async def reprocess_receipt(
    receipt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Re-run OCR on an existing receipt — preprocesses image and resets status."""
    try:
        receipt = await get_receipt(db, receipt_id, current_user.id)
    except ReceiptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )

    image_path = Path(receipt.image_path)
    if not image_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt image file not found on disk",
        )

    await preprocess_image(str(image_path))
    receipt.status = "pending"
    receipt.ocr_confidence = None
    receipt.ocr_raw_text = None
    await db.commit()
    await db.refresh(receipt)
    return receipt


@router.get("/{receipt_id}/image")
async def get_receipt_image(
    receipt_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Serve the receipt image file."""
    try:
        receipt = await get_receipt(db, receipt_id, current_user.id)
    except ReceiptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found",
        )

    image_path = Path(receipt.image_path)
    if not image_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt image file not found on disk",
        )

    return FileResponse(
        path=str(image_path),
        media_type="image/jpeg",
        filename=image_path.name,
    )
