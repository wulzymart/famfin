"""Authentication service for FamFin."""

from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User
from app.schemas.user import UserCreate


class AuthError(Exception):
    """Base exception for authentication errors."""
    pass


class DuplicateUserError(AuthError):
    """Raised when username or email already exists."""
    pass


class TokenPayload(BaseModel):
    """Decoded JWT payload."""

    sub: int
    username: str
    role: str
    exp: datetime


def hash_password(password: str) -> str:
    """Hash a password with bcrypt (12 rounds)."""

    return bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt(rounds=12)
    ).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its bcrypt hash."""

    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(user: User) -> str:
    """Create a JWT access token for a user (30-minute expiry)."""

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expiration_minutes
    )
    payload = {
        "sub": user.id,
        "username": user.username,
        "role": user.role,
        "exp": expire,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str, verify_exp: bool = True) -> TokenPayload:
    """Decode and validate a JWT token. Raises on failure.

    Args:
        token: The JWT token string.
        verify_exp: If False, allows decoding expired tokens (for refresh).
    """
    options = {} if verify_exp else {"verify_exp": False}
    payload = jwt.decode(
        token, settings.jwt_secret, algorithms=["HS256"], options=options
    )
    return TokenPayload(**payload)


async def register_user(db: AsyncSession, user_data: UserCreate) -> User:
    """Register a new user with hashed password."""

    # Check uniqueness of username
    result = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if result.scalar_one_or_none():
        raise DuplicateUserError("Username or email already registered")

    # Check uniqueness of email
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    if result.scalar_one_or_none():
        raise DuplicateUserError("Username or email already registered")

    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        display_name=user_data.display_name,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise DuplicateUserError("Username or email already registered")
    await db.refresh(user)
    return user


async def authenticate_user(
    db: AsyncSession, username: str, password: str
) -> User | None:
    """Authenticate a user by username and password."""

    result = await db.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user
