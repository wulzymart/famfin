"""AI provider factory for selecting and instantiating AI providers."""

import logging
from typing import Type

from app.ai.providers.base import BaseProvider
from app.config import settings

logger = logging.getLogger(__name__)

_PROVIDER_REGISTRY: dict[str, Type[BaseProvider]] = {}


def register_provider(name: str, provider_cls: Type[BaseProvider]) -> None:
    """Register a provider class under a given name."""
    _PROVIDER_REGISTRY[name] = provider_cls


def _load_provider(name: str) -> Type[BaseProvider]:
    """Lazily import and return the provider class for the given name."""
    if name in _PROVIDER_REGISTRY:
        return _PROVIDER_REGISTRY[name]

    if name == "openrouter":
        from app.ai.providers.openrouter import OpenRouterProvider
        register_provider("openrouter", OpenRouterProvider)
        return OpenRouterProvider
    elif name == "ollama":
        from app.ai.providers.ollama import OllamaProvider
        register_provider("ollama", OllamaProvider)
        return OllamaProvider
    else:
        raise ValueError(
            f"Unknown AI provider: '{name}'. "
            f"Supported: {', '.join(['openrouter', 'ollama'])}"
        )


def _get_model_for_capability(capability: str) -> str | None:
    """Return the model override for a given capability, or None for default."""
    capability_map = {
        "chat": settings.ai_chat_model,
        "vision": settings.ai_vision_model,
        "parser": settings.ai_parser_model,
        "savings": settings.ai_savings_model,
    }
    return capability_map.get(capability)


def get_provider(
    capability: str = "chat",
    provider_name: str | None = None,
) -> BaseProvider:
    """Get an AI provider instance for the given capability.

    Args:
        capability: One of 'chat', 'vision', 'parser', 'savings'.
        provider_name: Override the configured provider name.

    Returns:
        An instance of BaseProvider.
    """
    name = provider_name or settings.ai_provider
    try:
        provider_cls = _load_provider(name)
        return provider_cls()
    except (ImportError, ConnectionError, ValueError) as exc:
        logger.warning(
            "Failed to initialize provider '%s' for capability '%s': %s. "
            "Falling back to ollama.",
            name, capability, exc,
        )
        ollama_cls = _load_provider("ollama")
        return ollama_cls()
