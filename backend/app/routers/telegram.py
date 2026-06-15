"""Telegram bot API endpoints."""
import logging

from fastapi import APIRouter, Request

from app.telegram.bot import generate_link_code, process_update

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/telegram", tags=["telegram"])


@router.post("/webhook")
async def telegram_webhook(request: Request):
    """Receive Telegram bot webhook updates."""
    try:
        data = await request.json()
        await process_update(data)
        return {"status": "ok"}
    except Exception as exc:
        logger.error("Telegram webhook error: %s", exc)
        return {"status": "error", "detail": str(exc)}


@router.post("/set-webhook")
async def telegram_set_webhook():
    """Configure the Telegram bot webhook URL."""
    from app.telegram.bot import start_webhook
    await start_webhook()
    return {"status": "webhook configured"}


@router.get("/link-code/{user_id}")
async def get_link_code(user_id: int):
    """Generate a Telegram linking code for a user."""
    code = generate_link_code()
    # In production, store code in Redis/cache with expiry
    return {"user_id": user_id, "link_code": code}
