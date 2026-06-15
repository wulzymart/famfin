"""OCR processor for FamFin — extracts structured data from receipt images.

Uses the AI vision model to perform OCR on receipt images and extract
structured data including store info, line items, totals, and currency.
Designed for Nigerian receipt context (NGN currency, thermal paper handling).
"""

import json
import logging
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompts import RECEIPT_OCR_PROMPT
from app.ai.provider_factory import get_provider, _get_model_for_capability
from app.models.price_history import PriceHistory
from app.models.receipt import Receipt
from app.models.receipt_item import ReceiptItem
from app.services.receipt_service import preprocess_image

logger = logging.getLogger(__name__)


def _safe_float(value) -> float | None:
    """Safely convert a value to float, returning None on failure."""
    if value is None:
        return None
    try:
        result = float(value)
        if result != result:  # NaN check
            return None
        return result
    except (TypeError, ValueError):
        return None


def _safe_date(value) -> date | None:
    """Safely parse a YYYY-MM-DD date string, returning None on failure."""
    if not value or not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip())
    except (ValueError, TypeError):
        return None


async def _extract_receipt_data(image_path: str) -> dict:
    """Send a preprocessed receipt image to the vision model and parse JSON response.

    Args:
        image_path: Filesystem path to the receipt image.

    Returns:
        Parsed dict of receipt fields from the AI model response.
    """
    image_base64 = await preprocess_image(image_path)
    # preprocess_image returns bytes; vision providers expect a string
    if isinstance(image_base64, bytes):
        image_str = image_base64.decode("ascii")
    else:
        image_str = image_base64

    model = _get_model_for_capability("vision")
    provider = get_provider("vision")

    raw_response = await provider.vision(
        image_base64=image_str,
        prompt=RECEIPT_OCR_PROMPT,
        model=model,
    )

    # Strip markdown code fences if the model wraps JSON
    text = raw_response.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove first line (```json) and last line (```)
        if lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines[1:] if lines[0].strip().startswith("```") else lines)

    return json.loads(text)


async def process_receipt(
    db: AsyncSession, receipt_id: int, user_id: int
) -> Receipt:
    """Process a pending receipt through OCR extraction.

    Loads the receipt image, preprocesses it, sends it to the vision model,
    and stores the extracted structured data. On failure the receipt status
    is set to 'failed' and the receipt is returned unchanged.

    Args:
        db: Async database session.
        receipt_id: The ID of the receipt to process.
        user_id: Owner user ID for authorization.

    Returns:
        The updated Receipt instance (status='processed' or 'failed').
    """
    result = await db.execute(
        select(Receipt)
        .where(Receipt.id == receipt_id)
        .where(Receipt.user_id == user_id)
    )
    receipt = result.scalar_one_or_none()
    if receipt is None:
        logger.error("Receipt %d not found for user %d", receipt_id, user_id)
        raise ValueError(f"Receipt {receipt_id} not found")

    # Mark as processing
    receipt.status = "processing"
    await db.commit()

    try:
        data = await _extract_receipt_data(receipt.image_path)
    except Exception as exc:
        logger.exception("OCR extraction failed for receipt %d: %s", receipt_id, exc)
        receipt.status = "failed"
        await db.commit()
        await db.refresh(receipt)
        return receipt

    # Update receipt fields from extracted data
    receipt.store_name = data.get("store_name") or receipt.store_name
    receipt.store_address = data.get("store_address") or receipt.store_address
    receipt.receipt_date = _safe_date(data.get("receipt_date")) or receipt.receipt_date
    receipt.subtotal = _safe_float(data.get("subtotal"))
    receipt.tax = _safe_float(data.get("tax"))
    receipt.total = _safe_float(data.get("total"))
    receipt.currency = data.get("currency", "NGN")

    # Remove stale receipt items so we re-create them cleanly
    # (only meaningful on reprocessing — on fresh records there are none)
    stmt = select(ReceiptItem).where(ReceiptItem.receipt_id == receipt.id)
    existing_items = (await db.execute(stmt)).scalars().all()
    for old_item in existing_items:
        await db.delete(old_item)

    items = data.get("items") or []
    receipt_date = receipt.receipt_date or date.today()

    for item in items:
        if not isinstance(item, dict):
            continue
        name = item.get("name", "").strip()
        if not name:
            continue

        quantity = _safe_float(item.get("quantity")) or 1
        unit_price = _safe_float(item.get("unit_price"))
        total_price = _safe_float(item.get("total_price"))

        receipt_item = ReceiptItem(
            receipt_id=receipt.id,
            name=name,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            is_grocery=item.get("is_grocery", False),
        )
        db.add(receipt_item)
        await db.flush()  # Get the receipt_item.id before creating price_history

        # Update price_history for grocery items
        if receipt_item.is_grocery and total_price is not None:
            price_record = PriceHistory(
                item_name=name,
                store_name=receipt.store_name,
                price=total_price,
                quantity=quantity,
                unit="piece",
                date=receipt_date,
                receipt_item_id=receipt_item.id,
                user_id=user_id,
            )
            db.add(price_record)

    receipt.status = "processed"
    await db.commit()
    await db.refresh(receipt)
    return receipt


async def reprocess_receipt(
    db: AsyncSession, receipt_id: int, user_id: int
) -> Receipt:
    """Reset a receipt to pending and re-run OCR extraction.

    Useful when OCR failed or produced incorrect results and the user wants
    the system to retry.

    Args:
        db: Async database session.
        receipt_id: The ID of the receipt to reprocess.
        user_id: Owner user ID for authorization.

    Returns:
        The updated Receipt instance after re-processing.
    """
    result = await db.execute(
        select(Receipt)
        .where(Receipt.id == receipt_id)
        .where(Receipt.user_id == user_id)
    )
    receipt = result.scalar_one_or_none()
    if receipt is None:
        logger.error(
            "Receipt %d not found for user %d during reprocess",
            receipt_id, user_id,
        )
        raise ValueError(f"Receipt {receipt_id} not found")

    receipt.status = "pending"
    await db.commit()

    return await process_receipt(db, receipt_id, user_id)
