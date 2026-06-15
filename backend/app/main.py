"""FastAPI application entry point for FamFin."""

import logging
import time
import uuid

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import async_session_factory, init_db
from app.routers import (
    ai,
    auth,
    budgets,
    categories,
    consent,
    dashboard,
    export,
    grocery,
    receipts,
    reminders,
    telegram,
    transactions,
)
from app.telegram.bot import start_webhook, stop_bot
from app.services.seed_categories import seed_default_categories
from app.telegram.webhook import setup_webhook, shutdown_webhook

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FamFin API",
    description="Family Finance Manager — Self-hosted, local-only",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(receipts.router, prefix="/api")
app.include_router(grocery.router, prefix="/api")
app.include_router(budgets.router, prefix="/api")
app.include_router(reminders.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(telegram.router, prefix="/api")
app.include_router(export.router, prefix="/api")
app.include_router(consent.router, prefix="/api")


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log all incoming requests with timing and correlation ID."""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4())[:8])
    start = time.monotonic()
    logger.info(
        "→ %s %s [%s]", request.method, request.url.path, request_id
    )
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.exception(
            "✕ %s %s [%s] — unhandled exception: %s",
            request.method, request.url.path, request_id, exc,
        )
        raise
    elapsed = (time.monotonic() - start) * 1000
    logger.info(
        "← %s %s [%s] %d (%.1fms)",
        request.method, request.url.path, request_id,
        response.status_code, elapsed,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 Not Found errors."""
    return JSONResponse(
        status_code=404,
        content={"error": "Resource not found", "code": "NOT_FOUND"},
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 Internal Server errors."""
    logger.exception("Internal server error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "code": "INTERNAL_ERROR"},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc):
    """Handle ValueError exceptions."""
    return JSONResponse(
        status_code=400,
        content={"error": str(exc), "code": "VALIDATION_ERROR"},
    )


@app.exception_handler(status.HTTP_401_UNAUTHORIZED)
async def unauthorized_handler(request: Request, exc):
    """Handle 401 Unauthorized errors."""
    return JSONResponse(
        status_code=401,
        content={
            "error": "Authentication required",
            "code": "UNAUTHORIZED",
            "details": exc.detail if hasattr(exc, "detail") else "Invalid or missing credentials",
        },
    )


@app.exception_handler(status.HTTP_403_FORBIDDEN)
async def forbidden_handler(request: Request, exc):
    """Handle 403 Forbidden errors."""
    return JSONResponse(
        status_code=403,
        content={
            "error": "Access denied",
            "code": "FORBIDDEN",
            "details": exc.detail if hasattr(exc, "detail") else "Insufficient permissions",
        },
    )


@app.on_event("startup")
async def on_startup():
    """Initialize the database, seed default data, and start Telegram bot."""
    logger.info("Starting FamFin API — environment: %s", settings.app_env)
    await init_db()
    async with async_session_factory() as db:
        seeded = await seed_default_categories(db)
        if seeded > 0:
            logger.info("Seeded %d default categories", seeded)
    logger.info("Database initialized successfully")
    await start_webhook()


@app.on_event("shutdown")
async def on_shutdown():
    """Cleanup on application shutdown."""
    logger.info("Shutting down FamFin API")
    await stop_bot()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": "FamFin API", "version": "0.1.0"}
