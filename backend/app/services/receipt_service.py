"""Receipt service for FamFin — upload, CRUD, image preprocessing, and item categorization."""

import base64
import json
import logging
import uuid
from datetime import date
from io import BytesIO
from pathlib import Path

import aiofiles
from PIL import Image
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.categorizer import _resolve_category, _get_fallback_category, _STANDARD_CATEGORIES
from app.models.receipt import Receipt
from app.models.receipt_item import ReceiptItem
from app.models.price_history import PriceHistory

logger = logging.getLogger(__name__)

GROCERY_CATEGORY_NAMES = {"Groceries", "Food & Dining", "Personal Care"}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
RECEIPTS_DIR = Path("/data/receipts")
MAX_IMAGE_DIMENSION = 1920
JPEG_QUALITY = 85


class ReceiptFileError(Exception):
    """Raised when a receipt file fails validation."""
    pass


class ReceiptNotFoundError(Exception):
    """Raised when a receipt is not found or not owned by the user."""
    pass


def _validate_file(content_type: str, filename: str, content_length: int) -> None:
    """Validate file type and size before processing."""
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise ReceiptFileError(
            f"Invalid file type: {content_type}. Only JPEG and PNG are allowed."
        )
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ReceiptFileError(
            f"Invalid file extension: {ext}. Only .jpg, .jpeg, .png are allowed."
        )
    if content_length > MAX_FILE_SIZE:
        raise ReceiptFileError(
            f"File too large: {content_length} bytes. Maximum is {MAX_FILE_SIZE} bytes (10 MB)."
        )


async def upload_receipt(
    db: AsyncSession, user_id: int, file_content: bytes, content_type: str, filename: str
) -> Receipt:
    """Save a receipt image and create a pending Receipt record."""
    _validate_file(content_type, filename, len(file_content))

    today = date.today().isoformat()
    file_uuid = uuid.uuid4().hex[:12]
    stored_name = f"{today}_{file_uuid}.jpg"

    user_dir = RECEIPTS_DIR / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    file_path = user_dir / stored_name

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(file_content)

    receipt = Receipt(
        user_id=user_id,
        image_path=str(file_path),
        status="pending",
    )
    db.add(receipt)
    await db.commit()
    await db.refresh(receipt)
    return receipt


async def get_receipt(db: AsyncSession, receipt_id: int, user_id: int) -> Receipt:
    """Fetch a single receipt by ID, ensuring user ownership."""
    result = await db.execute(
        select(Receipt)
        .where(Receipt.id == receipt_id)
        .where(Receipt.user_id == user_id)
    )
    receipt = result.scalar_one_or_none()
    if receipt is None:
        raise ReceiptNotFoundError("Receipt not found")
    return receipt


async def get_receipts(
    db: AsyncSession,
    user_id: int,
    status: str | None = None,
    page: int = 1,
    limit: int = 50,
) -> dict:
    """Return paginated receipts for a user with optional status filter."""
    limit = min(limit, 100)

    query = select(Receipt).where(Receipt.user_id == user_id)
    count_query = select(func.count(Receipt.id)).where(Receipt.user_id == user_id)

    if status is not None:
        query = query.where(Receipt.status == status)
        count_query = count_query.where(Receipt.status == status)

    offset = (page - 1) * limit
    query = (
        query.order_by(Receipt.created_at.desc()).offset(offset).limit(limit)
    )

    result = await db.execute(query)
    receipts = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total = count_result.scalar_one()
    pages = (total + limit - 1) // limit if total > 0 else 1

    return {
        "items": receipts,
        "total": total,
        "page": page,
        "pages": pages,
    }


async def update_receipt(
    db: AsyncSession,
    receipt_id: int,
    data: dict,
    user_id: int,
) -> Receipt:
    """Update receipt data — used for manual OCR correction."""
    receipt = await get_receipt(db, receipt_id, user_id)

    update_data = {k: v for k, v in data.items() if v is not None}
    for field, value in update_data.items():
        setattr(receipt, field, value)

    await db.commit()
    await db.refresh(receipt)
    return receipt


async def delete_receipt(db: AsyncSession, receipt_id: int, user_id: int) -> None:
    """Delete a receipt and its associated image file."""
    receipt = await get_receipt(db, receipt_id, user_id)

    image_path = Path(receipt.image_path)
    if image_path.exists():
        image_path.unlink()

    await db.delete(receipt)
    await db.commit()


_BATCH_CATEGORIZE_PROMPT = """Categorize each receipt line item into ONE category:
Food & Dining, Transport, Groceries, Utilities, Rent/Housing, Healthcare,
Education, Entertainment, Clothing, Personal Care, Gifts/Donations, Savings,
Airtime/Data, Church Offering, Salary, Business Income, Investment Returns, Other Income

Nigerian context: Bolt/Uber=Transport, DSTV=Entertainment, NEPA=Utilities,
Airtel/MTN/Data=Airtime/Data, Offering/Tithe=Church Offering,
Shoprite/Rice/Market=Groceries, Restaurant/Buka=Food & Dining,
Shampoo/Soap/Toothpaste=Personal Care

Return ONLY a JSON array (no markdown), one entry per item, same order:
[{"category_id": "<category name>", "confidence": <0.0-1.0>}, ...]

Items:
{items}"""


async def _apply_category(db: AsyncSession, user_id: int, item: ReceiptItem, cat_name: str) -> None:
    """Resolve a category name and apply it to a receipt item."""
    category = await _resolve_category(db, user_id, cat_name)
    if category is None:
        for std_name in _STANDARD_CATEGORIES:
            if std_name.lower() == cat_name.lower():
                category = await _resolve_category(db, user_id, std_name)
                break
    if category is None:
        category = await _get_fallback_category(db, user_id, "expense")
    item.category_id = category.id
    item.is_grocery = category.name in GROCERY_CATEGORY_NAMES


async def categorize_receipt_items(db: AsyncSession, receipt_id: int, user_id: int) -> Receipt:
    """Categorize receipt items and update price history for groceries.

    Uses batch AI categorization for uncategorized items, flags grocery items,
    and creates price history records for grocery items.
    """
    receipt = await get_receipt(db, receipt_id, user_id)

    result = await db.execute(
        select(ReceiptItem).where(ReceiptItem.receipt_id == receipt_id)
    )
    items = list(result.scalars().all())

    uncategorized = [item for item in items if item.category_id is None]

    if uncategorized:
        item_lines = "\n".join(
            f"{i + 1}. {item.name}" for i, item in enumerate(uncategorized)
        )
        prompt = _BATCH_CATEGORIZE_PROMPT.format(items=item_lines)

        category_map: dict[int, str] = {}
        try:
            from app.ai.provider_factory import get_provider
            provider = get_provider("chat")
            response = await provider.chat(
                messages=[{"role": "user", "content": prompt}]
            )
            parsed = json.loads(response.strip())
            if isinstance(parsed, list) and len(parsed) == len(uncategorized):
                for idx, entry in enumerate(parsed):
                    if isinstance(entry, dict):
                        cat_name = entry.get("category_id")
                        if cat_name and isinstance(cat_name, str):
                            category_map[idx] = cat_name
        except Exception as exc:
            logger.warning(
                "Batch categorization failed for receipt %d, falling back to individual: %s",
                receipt_id, exc,
            )
            from app.ai.categorizer import categorize_expense
            for idx, item in enumerate(uncategorized):
                try:
                    category = await categorize_expense(db, user_id, item.name)
                    if category:
                        category_map[idx] = category.name
                except Exception as inner_exc:
                    logger.error(
                        "Individual categorization failed for item %r: %s",
                        item.name, inner_exc,
                    )

        for idx, item in enumerate(uncategorized):
            cat_name = category_map.get(idx)
            if cat_name:
                await _apply_category(db, user_id, item, cat_name)
            else:
                fallback = await _get_fallback_category(db, user_id, "expense")
                item.category_id = fallback.id
                item.is_grocery = fallback.name in GROCERY_CATEGORY_NAMES

    # Update price history for grocery items
    store_name = receipt.store_name
    receipt_date = receipt.receipt_date or date.today()
    for item in items:
        if item.is_grocery and item.total_price is not None:
            db.add(PriceHistory(
                item_name=item.name,
                store_name=store_name,
                price=item.total_price,
                quantity=item.quantity,
                unit=None,
                date=receipt_date,
                receipt_item_id=item.id,
                user_id=user_id,
            ))

    await db.commit()
    await db.refresh(receipt)
    return receipt


async def preprocess_image(image_path: str) -> bytes:
    """Preprocess a receipt image for AI vision model.

    Resizes to max 1920px, converts to JPEG, compresses at quality 85,
    returns base64-encoded bytes.
    """
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        width, height = img.size
        max_dim = max(width, height)
        if max_dim > MAX_IMAGE_DIMENSION:
            scale = MAX_IMAGE_DIMENSION / max_dim
            img = img.resize(
                (int(width * scale), int(height * scale)), Image.LANCZOS
            )
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=JPEG_QUALITY, optimize=True)
        buffer.seek(0)

    return base64.b64encode(buffer.getvalue())