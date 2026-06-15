"""Inline keyboards for FamFin Telegram bot."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.telegram import keyboards as kb


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main quick-action keyboard."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Add Expense", callback_data="quick_expense"),
            InlineKeyboardButton("Add Income", callback_data="quick_income"),
        ],
        [
            InlineKeyboardButton("Balance", callback_data="cmd_balance"),
            InlineKeyboardButton("Budget", callback_data="cmd_budget"),
        ],
        [
            InlineKeyboardButton("Grocery List", callback_data="cmd_grocery"),
            InlineKeyboardButton("Summary", callback_data="cmd_summary"),
        ],
    ])


def receipt_confirm_keyboard(receipt_id: int) -> InlineKeyboardMarkup:
    """Keyboard for confirming or rejecting a parsed receipt."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Save All", callback_data=f"receipt_save:{receipt_id}"),
            InlineKeyboardButton("Edit Items", callback_data=f"receipt_edit:{receipt_id}"),
        ],
        [
            InlineKeyboardButton("Cancel", callback_data=f"receipt_cancel:{receipt_id}"),
        ],
    ])


def transaction_confirm_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for confirming a parsed text transaction."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Save", callback_data="tx_save"),
            InlineKeyboardButton("Change Category", callback_data="tx_category"),
        ],
        [
            InlineKeyboardButton("Cancel", callback_data="tx_cancel"),
        ],
    ])


def category_keyboard(categories: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    """Keyboard for selecting a category from a list of (id, name) tuples."""
    buttons = [
        [InlineKeyboardButton(name, callback_data=f"cat:{cat_id}")]
        for cat_id, name in categories
    ]
    buttons.append([InlineKeyboardButton("Cancel", callback_data="cat_cancel")])
    return InlineKeyboardMarkup(buttons)


def budget_period_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for selecting budget report period."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("This Week", callback_data="budget_period:week"),
            InlineKeyboardButton("This Month", callback_data="budget_period:month"),
        ],
        [
            InlineKeyboardButton("This Year", callback_data="budget_period:year"),
        ],
    ])
