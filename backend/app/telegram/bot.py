"""Telegram bot integration for FamFin."""

import logging
import secrets

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from app.config import settings
from app.telegram.handlers import error_handler
from app.telegram.handlers import handle_balance, handle_budget, handle_grocery
from app.telegram.handlers import handle_help, handle_link_code, handle_spent
from app.telegram.handlers import handle_start, handle_summary
from app.telegram.handlers import handle_photo, handle_text
from app.telegram.scheduler import start_scheduler, stop_scheduler

logger = logging.getLogger(__name__)

_application: Application | None = None


def _build_application() -> Application:
    """Build and configure the python-telegram-bot Application."""
    app = Application.builder().token(settings.telegram_bot_token).build()

    # Command handlers
    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("help", handle_help))
    app.add_handler(CommandHandler("balance", handle_balance))
    app.add_handler(CommandHandler("spent", handle_spent))
    app.add_handler(CommandHandler("grocery", handle_grocery))
    app.add_handler(CommandHandler("budget", handle_budget))
    app.add_handler(CommandHandler("summary", handle_summary))

    # Photo handler — must be before text handler
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    # Text handler — catches all non-command text
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Error handler
    app.add_error_handler(error_handler)

    return app


async def init_bot() -> Application:
    """Initialize the Telegram bot application."""
    global _application
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN not set — bot will not start")
        return None
    _application = _build_application()
    await _application.initialize()
    logger.info("Telegram bot application initialized")
    return _application


async def start_webhook() -> None:
    """Start the bot in webhook mode."""
    global _application
    if _application is None:
        await init_bot()
    if _application is None:
        return

    await _application.start()

    if settings.telegram_webhook_url:
        await _application.bot.set_webhook(
            url=f"{settings.telegram_webhook_url}/api/telegram/webhook",
            allowed_updates=Update.ALL_TYPES,
        )
        logger.info("Telegram webhook set to %s", settings.telegram_webhook_url)

    start_scheduler(_application)
    logger.info("Telegram bot webhook started")


async def stop_bot() -> None:
    """Stop the Telegram bot gracefully."""
    global _application
    stop_scheduler()
    if _application is not None:
        try:
            if settings.telegram_webhook_url:
                await _application.bot.delete_webhook()
                logger.info("Telegram webhook deleted")
        except Exception as exc:
            logger.warning("Failed to delete webhook: %s", exc)
        await _application.stop()
        await _application.shutdown()
        _application = None
        logger.info("Telegram bot stopped")


async def process_update(update_data: dict) -> None:
    """Process an incoming Telegram update from the webhook."""
    global _application
    if _application is None:
        logger.error("Telegram bot not initialized — cannot process update")
        return
    update = Update.de_json(update_data, _application.bot)
    await _application.process_update(update)


def generate_link_code() -> str:
    """Generate a one-time 8-character linking code."""
    return secrets.token_hex(4)
