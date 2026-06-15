"""Data export endpoints for FamFin."""
import csv
import io
import json
import logging
from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/csv")
async def export_csv(
    date_from: date = Query(None),
    date_to: date = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export transactions as CSV."""
    query = select(Transaction).where(Transaction.user_id == current_user.id)
    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    query = query.order_by(Transaction.date.desc())

    result = await db.execute(query)
    transactions = result.scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Type", "Category", "Amount (NGN)", "Description", "Source"])

    for tx in transactions:
        writer.writerow([
            tx.date.isoformat(),
            tx.type,
            tx.category.name if tx.category else "Uncategorized",
            f"{tx.amount:.2f}",
            tx.description or "",
            tx.source,
        ])

    output.seek(0)
    filename = f"famfin_export_{current_user.username}_{date.today().isoformat()}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/json")
async def export_json(
    date_from: date = Query(None),
    date_to: date = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export all user data as JSON (GDPR data portability)."""
    query = select(Transaction).where(Transaction.user_id == current_user.id)
    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    query = query.order_by(Transaction.date.desc())

    result = await db.execute(query)
    transactions = result.scalars().all()

    data = {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "display_name": current_user.display_name,
        },
        "export_date": date.today().isoformat(),
        "transactions": [
            {
                "id": tx.id,
                "date": tx.date.isoformat(),
                "type": tx.type,
                "amount": tx.amount,
                "description": tx.description,
                "source": tx.source,
                "category": tx.category.name if tx.category else None,
                "notes": tx.notes,
            }
            for tx in transactions
        ],
    }

    filename = f"famfin_export_{current_user.username}_{date.today().isoformat()}.json"
    return StreamingResponse(
        iter([json.dumps(data, indent=2)]),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
