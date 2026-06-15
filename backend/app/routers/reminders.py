"""Reminders router for FamFin."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.reminder import (
    ReminderCreate,
    ReminderResponse,
    ReminderUpdate,
)
from app.services.reminder_service import (
    create_reminder,
    delete_reminder,
    get_reminder,
    get_reminders,
    send_reminder,
    update_reminder,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("/", response_model=list[ReminderResponse])
async def list_reminders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all reminders for the current user."""
    return await get_reminders(db, current_user.id)


@router.post("/", response_model=ReminderResponse, status_code=201)
async def add_reminder(
    data: ReminderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new reminder."""
    return await create_reminder(db, data, current_user.id)


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def read_reminder(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single reminder by ID."""
    try:
        return await get_reminder(db, reminder_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def edit_reminder(
    reminder_id: int,
    data: ReminderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing reminder."""
    try:
        return await update_reminder(db, reminder_id, data, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.delete("/{reminder_id}", status_code=204)
async def remove_reminder(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a reminder."""
    try:
        await delete_reminder(db, reminder_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )


@router.post("/{reminder_id}/test", response_model=ReminderResponse)
async def test_reminder(
    reminder_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send a test notification for a reminder."""
    try:
        reminder = await get_reminder(db, reminder_id, current_user.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        )

    sent = await send_reminder(reminder)
    if sent:
        await db.commit()
        await db.refresh(reminder)
    return reminder
