"""Reminder service for FamFin."""

import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reminder import Reminder
from app.schemas.reminder import ReminderCreate, ReminderUpdate

logger = logging.getLogger(__name__)


async def get_reminders(
    db: AsyncSession, user_id: int
) -> list[Reminder]:
    """Return all reminders for a user, active first then by creation date."""
    result = await db.execute(
        select(Reminder)
        .where(Reminder.user_id == user_id)
        .order_by(Reminder.is_active.desc(), Reminder.created_at.desc())
    )
    return list(result.scalars().all())


async def get_reminder(
    db: AsyncSession, reminder_id: int, user_id: int
) -> Reminder:
    """Fetch a single reminder by ID, ensuring user ownership."""
    result = await db.execute(
        select(Reminder)
        .where(Reminder.id == reminder_id)
        .where(Reminder.user_id == user_id)
    )
    reminder = result.scalar_one_or_none()
    if reminder is None:
        raise ValueError("Reminder not found")
    return reminder


async def create_reminder(
    db: AsyncSession, data: ReminderCreate, user_id: int
) -> Reminder:
    """Create a new reminder for the given user."""
    reminder = Reminder(**data.model_dump(), user_id=user_id)
    db.add(reminder)
    await db.commit()
    await db.refresh(reminder)
    return reminder


async def update_reminder(
    db: AsyncSession,
    reminder_id: int,
    data: ReminderUpdate,
    user_id: int,
) -> Reminder:
    """Update an existing reminder."""
    reminder = await get_reminder(db, reminder_id, user_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(reminder, field, value)
    await db.commit()
    await db.refresh(reminder)
    return reminder


async def delete_reminder(
    db: AsyncSession, reminder_id: int, user_id: int
) -> None:
    """Delete a reminder by ID."""
    reminder = await get_reminder(db, reminder_id, user_id)
    await db.delete(reminder)
    await db.commit()


async def send_reminder(reminder: Reminder) -> bool:
    """Send a reminder notification via Telegram if chat ID is configured.

    Updates the last_sent timestamp on success.
    Returns True if sent successfully, False otherwise.
    """
    if reminder.telegram_chat_id is None:
        logger.info(
            "Reminder %d has no telegram_chat_id, skipping send.",
            reminder.id,
        )
        return False

    try:
        from app.config import settings
        import httpx

        if not settings.telegram_bot_token:
            logger.warning("TELEGRAM_BOT_TOKEN not configured, cannot send.")
            return False

        text = f"🔔 *{reminder.title}*"
        if reminder.message:
            text += f"\n\n{reminder.message}"

        url = (
            f"https://api.telegram.org/bot{settings.telegram_bot_token}"
            f"/sendMessage"
        )
        payload = {
            "chat_id": reminder.telegram_chat_id,
            "text": text,
            "parse_mode": "Markdown",
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=10)
            response.raise_for_status()

        reminder.last_sent = datetime.utcnow()
        logger.info("Reminder %d sent to chat %d.", reminder.id, reminder.telegram_chat_id)
        return True
    except Exception as exc:
        logger.error("Failed to send reminder %d: %s", reminder.id, exc)
        return False
