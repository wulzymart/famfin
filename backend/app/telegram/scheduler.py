"""APScheduler-based scheduled jobs for FamFin Telegram bot."""

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram.ext import Application

from app.database import async_session_factory
from app.models.user import User
from app.services.dashboard_service import get_dashboard_summary
from app.telegram.utils import send_to_user

logger = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None


def start_scheduler(application: Application) -> None:
    """Start the APScheduler with all scheduled jobs."""
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        logger.warning("Scheduler already running")
        return

    _scheduler = AsyncIOScheduler(timezone="Africa/Lagos")
    _scheduler.add_job(
        _daily_reminder,
        trigger=CronTrigger(hour=20, minute=0),
        id="daily_reminder",
        name="Daily expense reminder",
        replace_existing=True,
    )
    _scheduler.add_job(
        _weekly_summary,
        trigger=CronTrigger(day_of_week="mon", hour=9, minute=0),
        id="weekly_summary",
        name="Weekly financial summary",
        replace_existing=True,
    )
    _scheduler.add_job(
        _monthly_report,
        trigger=CronTrigger(day=1, hour=9, minute=0),
        id="monthly_report",
        name="Monthly financial report",
        replace_existing=True,
    )
    _scheduler.set("application", application)
    _scheduler.start()
    logger.info("Telegram scheduler started")


def stop_scheduler() -> None:
    """Stop the APScheduler."""
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Telegram scheduler stopped")


async def _get_linked_users() -> list[User]:
    """Fetch all users who have linked their Telegram account."""
    async with async_session_factory() as db:
        from sqlalchemy import select
        result = await db.execute(
            select(User).where(User.telegram_id.isnot(None)).where(User.is_active.is_(True))
        )
        return list(result.scalars().all())


async def _daily_reminder() -> None:
    """Send daily expense recording reminder at 8 PM."""
    logger.info("Running daily reminder job")
    users = await _get_linked_users()
    application = _scheduler.get("application") if _scheduler else None
    if application is None:
        return

    message = (
        "Don't forget to record today's expenses! "
        "Just send me a message like 'Spent 2000 on food' or snap a receipt."
    )
    for user in users:
        try:
            await send_to_user(application, user.telegram_id, message)
        except Exception as exc:
            logger.warning(
                "Failed to send daily reminder to user %d: %s", user.id, exc
            )


async def _weekly_summary() -> None:
    """Send weekly summary every Monday at 9 AM."""
    logger.info("Running weekly summary job")
    users = await _get_linked_users()
    application = _scheduler.get("application") if _scheduler else None
    if application is None:
        return

    from datetime import timedelta
    today = datetime.now(tz=timezone.utc).date()
    start = today - timedelta(days=today.weekday())
    end = start + timedelta(days=6)

    for user in users:
        try:
            async with async_session_factory() as db:
                summary = await get_dashboard_summary(
                    db, user.id, "weekly", start.isoformat()
                )
            msg = (
                f"Weekly Summary ({start:%b %d} – {end:%b %d})\n\n"
                f"Income: ₦{summary.total_income:,.2f}\n"
                f"Expenses: ₦{summary.total_expense:,.2f}\n"
                f"Net: ₦{summary.net_savings:,.2f}\n"
                f"Transactions: {summary.transaction_count}"
            )
            await send_to_user(application, user.telegram_id, msg)
        except Exception as exc:
            logger.warning(
                "Failed to send weekly summary to user %d: %s", user.id, exc
            )


async def _monthly_report() -> None:
    """Send monthly report on the 1st of each month."""
    logger.info("Running monthly report job")
    users = await _get_linked_users()
    application = _scheduler.get("application") if _scheduler else None
    if application is None:
        return

    from datetime import timedelta
    today = datetime.now(tz=timezone.utc).date()
    first_of_month = today.replace(day=1)

    for user in users:
        try:
            async with async_session_factory() as db:
                summary = await get_dashboard_summary(
                    db, user.id, "monthly", first_of_month.isoformat()
                )
            msg = (
                f"Monthly Report — {today.strftime('%B %Y')}\n\n"
                f"Income: ₦{summary.total_income:,.2f}\n"
                f"Expenses: ₦{summary.total_expense:,.2f}\n"
                f"Net Savings: ₦{summary.net_savings:,.2f}\n"
                f"Savings Rate: {summary.savings_rate * 100:.1f}%\n"
                f"Transactions: {summary.transaction_count}"
            )
            await send_to_user(application, user.telegram_id, msg)
        except Exception as exc:
            logger.warning(
                "Failed to send monthly report to user %d: %s", user.id, exc
            )
