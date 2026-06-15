"""Database connection setup for FamFin backend."""

from collections.abc import AsyncGenerator

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


def _set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable WAL mode and foreign keys on each new connection."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def _set_encryption(dbapi_connection, connection_record):
    """Enable SQLCipher encryption if ENCRYPTION_KEY is set."""
    if settings.encryption_key:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA key=?", (settings.encryption_key,))
        cursor.close()


# Convert sqlite URL to async aiosqlite URL
_db_url = settings.database_url
if _db_url.startswith("sqlite:///"):
    _db_url = _db_url.replace("sqlite:///", "sqlite+aiosqlite:///")

engine = create_async_engine(_db_url, echo=settings.app_env == "development")

event.listen(engine.sync_engine, "connect", _set_sqlite_pragma)

if settings.encryption_key:
    event.listen(engine.sync_engine, "connect", _set_encryption)

async_session_factory = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that provides an async database session."""
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """Create all database tables and views."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("""
                CREATE VIEW IF NOT EXISTS v_monthly_summary AS
                SELECT
                    user_id,
                    strftime('%Y-%m', date) as month,
                    type,
                    SUM(amount) as total,
                    COUNT(*) as count
                FROM transactions
                GROUP BY user_id, strftime('%Y-%m', date), type
            """)
        )
        await conn.execute(
            text("""
                CREATE VIEW IF NOT EXISTS v_budget_status AS
                SELECT
                    b.id as budget_id,
                    b.user_id,
                    b.name,
                    b.amount as budget_amount,
                    b.category_id,
                    b.period,
                    COALESCE(SUM(t.amount), 0) as spent,
                    b.amount - COALESCE(SUM(t.amount), 0) as remaining,
                    CASE WHEN b.amount > 0
                        THEN (COALESCE(SUM(t.amount), 0) / b.amount) * 100
                        ELSE 0
                    END as percent_used
                FROM budgets b
                LEFT JOIN transactions t ON t.category_id = b.category_id
                    AND t.type = 'expense'
                    AND t.date >= b.start_date
                    AND (b.end_date IS NULL OR t.date <= b.end_date)
                WHERE b.is_active = 1
                GROUP BY b.id
            """)
        )
