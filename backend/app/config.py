"""Configuration management for FamFin backend."""

import os

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # AI Provider
    ai_provider: str = "openrouter"
    ai_api_key: str = ""
    ai_model: str = ""
    ai_chat_model: str | None = None
    ai_vision_model: str | None = None
    ai_parser_model: str | None = None
    ai_savings_model: str | None = None

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "llama3.2"
    ollama_vision_model: str = "llava"

    # Database
    database_url: str = "sqlite:///./data/famfin.db"

    # Security
    secret_key: str = ""
    jwt_secret: str = ""
    jwt_expiration_minutes: int = 30

    # Telegram
    telegram_bot_token: str | None = None
    telegram_webhook_url: str | None = None

    # Backup
    encryption_key: str | None = None
    backup_dir: str = "/data/backups"

    # App
    app_env: str = "development"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Validate critical secrets on import
_DEFAULT_SECRETS = {"change-me", "secret", "default", "", "password", "admin"}

if not settings.secret_key or settings.secret_key.lower() in _DEFAULT_SECRETS:
    raise ValueError(
        "SECRET_KEY must be set to a non-default value. "
        "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
    )

if not settings.jwt_secret or settings.jwt_secret.lower() in _DEFAULT_SECRETS:
    raise ValueError(
        "JWT_SECRET must be set to a non-default value. "
        "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
    )
