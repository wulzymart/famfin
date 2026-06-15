"""Verify all models import and relationships resolve correctly."""

import sys
sys.path.insert(0, "/home/olawole/Projects/famfin/backend")

from app.models import (
    User, Category, Transaction, Receipt, ReceiptItem,
    GroceryList, GroceryItem, PriceHistory, Budget, Reminder,
)

models = [User, Category, Transaction, Receipt, ReceiptItem,
          GroceryList, GroceryItem, PriceHistory, Budget, Reminder]

print("All 10 models imported successfully.")
print()

print("Table names:")
for m in models:
    print(f"  {m.__tablename__:20s} -> {m.__name__}")

print()
print("Column counts:")
for m in models:
    cols = list(m.__table__.columns.keys())
    print(f"  {m.__name__:20s} -> {len(cols)} columns")

print()
print("Relationships:")
for m in models:
    rels = list(m.__mapper__.relationships.keys())
    if rels:
        print(f"  {m.__name__:20s} -> {rels}")

print()
print("Indexes:")
for m in models:
    idxs = [idx.name for idx in m.__table__.indexes]
    if idxs:
        print(f"  {m.__name__:20s} -> {idxs}")

print()
print("Foreign keys:")
for m in models:
    fks = []
    for col in m.__table__.columns:
        for fk in col.foreign_keys:
            fks.append(f"{col.name} -> {fk.target_fullname}")
    if fks:
        print(f"  {m.__name__:20s} -> {fks}")

print()
print("ALL CHECKS PASSED")
