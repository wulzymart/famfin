"""Receipt OCR processing for FamFin Telegram bot."""

import base64
import json
import logging

from app.ai.prompts import RECEIPT_OCR_PROMPT
from app.ai.provider_factory import get_provider

logger = logging.getLogger(__name__)


async def run_ocr_on_receipt(image_bytes: bytes) -> dict | None:
    """Run OCR on a preprocessed receipt image using the AI vision provider.

    Args:
        image_bytes: Preprocessed JPEG image bytes.

    Returns:
        Parsed receipt dict with store_name, total, items, etc.,
        or None if OCR fails.
    """
    try:
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        provider = get_provider("vision")
        response = await provider.vision(
            image_base64=encoded,
            prompt=RECEIPT_OCR_PROMPT,
        )
        text = response.strip()
        if text.startswith("```"):
            lines = text.splitlines()[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        return json.loads(text)
    except Exception as exc:
        logger.error("OCR failed: %s", exc)
        return None
