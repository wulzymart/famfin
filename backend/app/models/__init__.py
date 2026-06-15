"""SQLAlchemy ORM models for FamFin database.

Import order: parent tables (User, Category) before child tables so that
SQLAlchemy's registry can resolve back_populates references correctly.
"""

# Parent tables first (no FK dependencies on other app models)
from app.models.user import User  # noqa: F401
from app.models.category import Category  # noqa: F401

# Child tables (depend on User and/or Category)
from app.models.receipt import Receipt  # noqa: F401
from app.models.receipt_item import ReceiptItem  # noqa: F401
from app.models.grocery_list import GroceryList  # noqa: F401
from app.models.grocery_item import GroceryItem  # noqa: F401
from app.models.price_history import PriceHistory  # noqa: F401
from app.models.transaction import Transaction  # noqa: F401
from app.models.budget import Budget  # noqa: F401
from app.models.reminder import Reminder  # noqa: F401

__all__ = [
    "User",
    "Category",
    "Transaction",
    "Receipt",
    "ReceiptItem",
    "GroceryList",
    "GroceryItem",
    "PriceHistory",
    "Budget",
    "Reminder",
]
