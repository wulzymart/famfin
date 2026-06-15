"""Consent acknowledgment endpoints for FamFin (GDPR/NDPR compliance)."""
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.utils.security import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/consent", tags=["consent"])


CONSENT_TEXT = """
FamFin — Data Consent Agreement

By using FamFin, you consent to the processing of your personal financial data
for the purpose of personal finance management.

What we collect:
- Your name, email, and account information
- Your income and expense transactions
- Receipt images you upload
- Grocery purchase history

How we use it:
- To track and categorize your finances
- To provide budget planning and savings suggestions
- To generate financial reports and analytics

Your rights:
- Right to access: Export all your data at any time
- Right to erasure: Delete your account and all data permanently
- Right to portability: Download your data in standard formats (CSV/JSON)
- Right to object: Stop processing at any time by deleting your account

Data storage: All data is stored locally on your self-hosted instance.
No data is transmitted to external servers except for AI processing
(you can configure local AI via Ollama for full privacy).

This app is for personal/household use and qualifies for the personal/household
exemption under NDPA 2023 Section 3(1).
"""


@router.get("/text")
async def get_consent_text():
    """Return the full consent agreement text."""
    return {"consent_text": CONSENT_TEXT}


@router.post("/acknowledge")
async def acknowledge_consent(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record that the user has acknowledged the consent agreement."""
    # In production, store consent timestamp in a separate table
    # For now, we just log it
    logger.info(
        "User %s (id=%d) acknowledged consent at %s",
        current_user.username,
        current_user.id,
        datetime.now(timezone.utc).isoformat(),
    )
    return {
        "status": "acknowledged",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "Consent recorded. You can withdraw at any time by deleting your account.",
    }


@router.get("/status")
async def consent_status(
    current_user: User = Depends(get_current_user),
):
    """Check if the user has acknowledged consent."""
    # In production, check a consent_records table
    return {
        "user_id": current_user.id,
        "consent_required": True,
        "consent_acknowledged": False,  # Would check DB in production
    }
