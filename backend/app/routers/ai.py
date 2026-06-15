"""AI router for FamFin."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.categorizer import categorize_expense
from app.ai.chat_engine import process_message
from app.ai.nlp_parser import ParsedTransaction, parse_expense_text
from app.ai.savings_advice import get_savings_suggestions
from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import SavingsSuggestion
from app.utils.security import get_current_user

router = APIRouter(prefix="/ai", tags=["ai"])


# --- Request/Response schemas ---

class ParseRequest(BaseModel):
    text: str = Field(..., description="Freeform text to parse into a transaction")


class ParseResponse(BaseModel):
    amount: float
    description: str
    category_hint: str | None = None
    category_id: int | None = None
    date: str | None = None
    type: str = "expense"


class CategorizeRequest(BaseModel):
    description: str = Field(..., description="Transaction description to categorize")


class CategorizeResponse(BaseModel):
    category: str = Field(..., description="Resolved category name")
    category_id: int = Field(..., description="Resolved category ID")


class ChatRequest(BaseModel):
    message: str = Field(..., description="User's natural language query")


class SavingsAdviceResponse(BaseModel):
    suggestions: list[SavingsSuggestion]


# --- Endpoints ---

@router.post("/parse", response_model=ParseResponse)
async def ai_parse(
    data: ParseRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Parse natural language text into structured transaction data."""
    parsed: ParsedTransaction = await parse_expense_text(
        db, current_user.id, data.text
    )
    return ParseResponse(
        amount=parsed.amount,
        description=parsed.description,
        category_hint=parsed.category_hint,
        category_id=parsed.category_id,
        date=str(parsed.date) if parsed.date else None,
        type=parsed.type,
    )


@router.post("/categorize", response_model=CategorizeResponse)
async def ai_categorize(
    data: CategorizeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Categorize a transaction description using AI."""
    category = await categorize_expense(db, current_user.id, data.description)
    return CategorizeResponse(
        category=category.name,
        category_id=category.id,
    )


@router.post("/chat")
async def ai_chat(
    data: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Conversational AI endpoint for finance queries."""
    response = await process_message(db, current_user.id, data.message)
    return {"response": response}


@router.post("/savings-advice", response_model=list[SavingsSuggestion])
async def ai_savings_advice(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get AI-generated savings advice based on spending patterns."""
    return await get_savings_suggestions(db, current_user.id)
