"""Telegram webhook integration for FamFin."""
import logging

from app.telegram.bot import process_update, start_webhook, stop_bot

logger = logging.getLogger(__name__)


async def setup_webhook() -> None:
    """Set up Telegram webhook on application startup."""
    try:
        await start_webhook()
        logger.info("Telegram webhook configured")
    except Exception as exc:
        logger.warning("Failed to set up Telegram webhook: %s", exc)


async def shutdown_webhook() -> None:
    """Clean up Telegram webhook on application shutdown."""
    try:
        await stop_bot()
    except Exception as exc:
        logger.warning("Error stopping Telegram bot: %s", exc)
