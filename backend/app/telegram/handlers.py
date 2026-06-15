"""Telegram bot command and message handlers for FamFin."""

import logging
from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import ContextTypes

from app.ai.chat_engine import process_message as chat_process
from app.ai.nlp_parser import parse_expense_text
from app.database import async_session_factory
from app.models.user import User
from app.services.budget_service import get_budget_status
from app.services.dashboard_service import (
    get_category_breakdown,
    get_dashboard_summary,
)
from app.services.grocery_service import get_grocery_lists
from app.telegram.keyboards import (
    main_menu_keyboard,
    receipt_confirm_keyboard,
    transaction_confirm_keyboard,
)
from app.telegram.ocr import run_ocr_on_receipt
from app.telegram.utils import (
    format_naira,
    get_linked_user,
    get_user_id_by_code,
    link_telegram_user,
    parse_period,
)

logger = logging.getLogger(__name__)

# Temporary storage for pending transactions (in production, use Redis)
_pending_transactions: dict[int, dict] = {}


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors and notify the user gracefully."""
    logger.error("Telegram bot error: %s", context.error, exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "Sorry, something went wrong. Please try again."
            )
        except Exception:
            pass


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command — welcome and link account."""
    telegram_id = update.effective_user.id
    args = context.args

    user = await get_linked_user(telegram_id)
    if user:
        await update.message.reply_text(
            f"Welcome back, {user.display_name or user.username}!\n"
            "I'm your FamFin expense tracker. Send me a receipt photo or "
            "type an expense like 'Spent 2000 on food'.\n"
            "Use /help to see all commands.",
            reply_markup=main_menu_keyboard(),
        )
        return

    if args:
        code = args[0]
        user_id = get_user_id_by_code(code)
        if user_id and await link_telegram_user(telegram_id, user_id):
            async with async_session_factory() as db:
                from sqlalchemy import select
                from app.models.user import User
                result = await db.execute(select(User).where(User.id == user_id))
                user = result.scalar_one_or_none()
            name = user.display_name or user.username if user else "there"
            await update.message.reply_text(
                f"Account linked successfully! Welcome, {name}.\n"
                "Send me a receipt photo or type an expense to get started.\n"
                "Use /help to see all commands.",
                reply_markup=main_menu_keyboard(),
            )
        else:
            await update.message.reply_text(
                "Invalid or expired linking code. Please generate a new one "
                "from the FamFin dashboard."
            )
        return

    await update.message.reply_text(
        "Welcome to FamFin! I'm your family expense tracker.\n\n"
        "To get started, link your FamFin account:\n"
        "1. Log in to the FamFin dashboard\n"
        "2. Go to Settings → Telegram\n"
        "3. Copy the linking code and send it here: /start <code>\n\n"
        "Once linked, you can:\n"
        "• Send receipt photos for automatic OCR\n"
        "• Type expenses like 'Spent 5000 on Bolt'\n"
        "• Check your balance, budget, and more"
    )


async def handle_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command — show available commands."""
    await update.message.reply_text(
        "FamFin Bot Commands:\n\n"
        "/start — Link your account or see welcome message\n"
        "/balance — Show this month's income, expenses, and savings\n"
        "/spent [query] — Query spending (e.g. '/spent food this week')\n"
        "/grocery — Show your active grocery list\n"
        "/budget — Show budget status for this month\n"
        "/summary [week|month] — Get a financial summary report\n"
        "/help — Show this help message\n\n"
        "You can also:\n"
        "• Send a receipt photo for automatic OCR\n"
        "• Type expenses naturally: 'Spent 3500 on food'\n"
        "• Ask questions: 'How much did I spend on transport?'"
    )


async def handle_balance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /balance command — show current month summary."""
    user = await _require_linked_user(update)
    if not user:
        return

    today = datetime.now(tz=timezone.utc).date()
    first_of_month = today.replace(day=1)

    async with async_session_factory() as db:
        summary = await get_dashboard_summary(
            db, user.id, "monthly", first_of_month.isoformat()
        )

    await update.message.reply_text(
        f"Balance — {today.strftime('%B %Y')}\n\n"
        f"Income: {format_naira(summary.total_income)}\n"
        f"Expenses: {format_naira(summary.total_expense)}\n"
        f"Net Savings: {format_naira(summary.net_savings)}\n"
        f"Savings Rate: {summary.savings_rate * 100:.1f}%\n"
        f"Transactions: {summary.transaction_count}"
    )


async def handle_spent(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /spent [query] — query spending by category or description."""
    user = await _require_linked_user(update)
    if not user:
        return

    query = " ".join(context.args) if context.args else ""
    today = datetime.now(tz=timezone.utc).date()
    first_of_month = today.replace(day=1)

    async with async_session_factory() as db:
        from sqlalchemy import func, or_, select
        from app.models.category import Category
        from app.models.transaction import Transaction

        category = None
        if query:
            result = await db.execute(
                select(Category).where(
                    Category.name.ilike(f"%{query}%"),
                    Category.is_active.is_(True),
                    or_(Category.user_id.is_(None), Category.user_id == user.id),
                )
            )
            category = result.scalar_one_or_none()

        tx_query = (
            select(func.coalesce(func.sum(Transaction.amount), 0.0))
            .where(
                Transaction.user_id == user.id,
                Transaction.type == "expense",
                Transaction.date >= first_of_month,
            )
        )
        if category:
            tx_query = tx_query.where(Transaction.category_id == category.id)
        elif query:
            tx_query = tx_query.where(Transaction.description.ilike(f"%{query}%"))

        total = (await db.execute(tx_query)).scalar_one()

    if category:
        label = f"on {category.name}"
    elif query:
        label = f"matching '{query}'"
    else:
        label = "this month"

    await update.message.reply_text(
        f"You've spent {format_naira(float(total))} {label} in {today.strftime('%B %Y')}."
    )


async def handle_grocery(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /grocery command — show active grocery list."""
    user = await _require_linked_user(update)
    if not user:
        return

    async with async_session_factory() as db:
        lists = await get_grocery_lists(db, user.id)

    active = [gl for gl in lists if gl.is_active]
    if not active:
        await update.message.reply_text(
            "You don't have any active grocery lists. "
            "Create one from the FamFin dashboard."
        )
        return

    gl = active[0]
    items_text = []
    for item in gl.grocery_items:
        status = "✓" if item.is_purchased else "○"
        price = f" ~{format_naira(item.estimated_price)}" if item.estimated_price else ""
        items_text.append(f"{status} {item.name}{price}")

    items_str = "\n".join(items_text) if items_text else "No items yet."
    await update.message.reply_text(
        f"Grocery List: {gl.name}\n\n{items_str}"
    )


async def handle_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /budget command — show budget status."""
    user = await _require_linked_user(update)
    if not user:
        return

    async with async_session_factory() as db:
        statuses = await get_budget_status(db, user.id)

    if not statuses:
        await update.message.reply_text(
            "You haven't set up any budgets yet. "
            "Create budgets from the FamFin dashboard."
        )
        return

    lines = ["Budget Status\n"]
    for s in statuses:
        if not s.is_active:
            continue
        bar = _progress_bar(s.percent_used)
        lines.append(
            f"{s.name}\n"
            f"  {bar} {s.percent_used * 100:.0f}%\n"
            f"  Spent: {format_naira(s.spent)} / {format_naira(s.amount)}\n"
            f"  Remaining: {format_naira(s.remaining)}"
        )

    await update.message.reply_text("\n\n".join(lines))


async def handle_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /summary [week|month] — send financial report."""
    user = await _require_linked_user(update)
    if not user:
        return

    period = context.args[0] if context.args else "monthly"
    period, _ = parse_period(period)
    today = datetime.now(tz=timezone.utc).date()

    if period == "weekly":
        start = today - timedelta(days=today.weekday())
        label = f"Week of {start:%b %d}"
    else:
        start = today.replace(day=1)
        label = today.strftime("%B %Y")

    async with async_session_factory() as db:
        summary = await get_dashboard_summary(db, user.id, period, start.isoformat())
        breakdown = await get_category_breakdown(db, user.id, period, start.isoformat())

    msg = (
        f"Summary — {label}\n\n"
        f"Income: {format_naira(summary.total_income)}\n"
        f"Expenses: {format_naira(summary.total_expense)}\n"
        f"Net: {format_naira(summary.net_savings)}\n"
        f"Transactions: {summary.transaction_count}"
    )

    if breakdown:
        msg += "\n\nTop Categories:\n"
        for item in breakdown[:5]:
            msg += f"  {item.category_name}: {format_naira(item.total)}\n"

    await update.message.reply_text(msg.strip())


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle photo messages — download receipt, OCR, confirm."""
    user = await _require_linked_user(update)
    if not user:
        return

    await update.message.reply_text("Processing your receipt...")

    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)

        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            await file.download_to_drive(tmp.name)
            tmp_path = tmp.name

        import aiofiles
        from pathlib import Path
        async with aiofiles.open(tmp_path, "rb") as f:
            content = await f.read()

        from app.services.receipt_service import upload_receipt, preprocess_image
        async with async_session_factory() as db:
            receipt = await upload_receipt(
                db, user.id, content, "image/jpeg", f"telegram_{photo.file_id}.jpg"
            )

            preprocessed = await preprocess_image(tmp_path)
            ocr_text = await run_ocr_on_receipt(preprocessed)

            if ocr_text:
                receipt.store_name = ocr_text.get("store_name")
                receipt.subtotal = ocr_text.get("subtotal")
                receipt.tax = ocr_text.get("tax")
                receipt.total = ocr_text.get("total")
                receipt.receipt_date = ocr_text.get("receipt_date")
                receipt.status = "processed"
                await db.commit()

            Path(tmp_path).unlink(missing_ok=True)

            if ocr_text and ocr_text.get("total"):
                items_count = len(ocr_text.get("items", []))
                await update.message.reply_text(
                    f"Receipt processed!\n"
                    f"Store: {ocr_text.get('store_name', 'Unknown')}\n"
                    f"Total: {format_naira(ocr_text['total'])}\n"
                    f"Items found: {items_count}\n\n"
                    "Saving as expense...",
                    reply_markup=receipt_confirm_keyboard(receipt.id),
                )
            else:
                await update.message.reply_text(
                    "I couldn't read the receipt clearly. "
                    "Please type the amount manually, e.g. 'Spent 5000 on groceries'."
                )

    except Exception as exc:
        logger.error("Receipt processing failed: %s", exc, exc_info=True)
        await update.message.reply_text(
            "Failed to process receipt. Please try again or type the expense manually."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages — parse as expense/income or conversational query."""
    user = await _require_linked_user(update)
    if not user:
        return

    text = update.message.text.strip()
    if not text:
        return

    try:
        async with async_session_factory() as db:
            parsed = await parse_expense_text(db, user.id, text)
    except Exception as exc:
        logger.warning("NLP parse failed: %s", exc)
        parsed = None

    if parsed and parsed.amount > 0:
        _pending_transactions[user.id] = {
            "amount": parsed.amount,
            "description": parsed.description,
            "category_id": parsed.category_id,
            "type": parsed.type,
            "date": parsed.date.isoformat(),
        }

        cat_text = f" ({parsed.category_hint})" if parsed.category_hint else ""
        await update.message.reply_text(
            f"I understood:\n"
            f"  {parsed.type.capitalize()}: {format_naira(parsed.amount)}\n"
            f"  Description: {parsed.description}{cat_text}\n\n"
            "Save this transaction?",
            reply_markup=transaction_confirm_keyboard(),
        )
    else:
        try:
            async with async_session_factory() as db:
                response = await chat_process(db, user.id, text)
            await update.message.reply_text(response)
        except Exception as exc:
            logger.error("Chat processing failed: %s", exc)
            await update.message.reply_text(
                "I'm having trouble processing that right now. "
                "Try typing an expense like 'Spent 2000 on food'."
            )


async def _require_linked_user(update: Update) -> User | None:
    """Check if the Telegram user is linked; send prompt if not."""
    user = await get_linked_user(update.effective_user.id)
    if user is None:
        await update.message.reply_text(
            "Please link your FamFin account first.\n"
            "Send /start to get linking instructions."
        )
    return user


def _progress_bar(percent: float, width: int = 10) -> str:
    """Render a text progress bar."""
    filled = int(min(percent, 1.0) * width)
    bar = "█" * filled + "░" * (width - filled)
    if percent > 1.0:
        bar = "█" * width + "!"
    return f"[{bar}]"
