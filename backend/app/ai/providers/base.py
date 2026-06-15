"""Abstract base provider interface for AI providers."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class BaseProvider(ABC):
    """Abstract interface that all AI providers must implement."""

    @abstractmethod
    async def chat(self, messages: list[dict[str, str]], model: str | None = None) -> str:
        """Send a chat completion request and return the response text."""
        ...

    @abstractmethod
    async def chat_stream(
        self, messages: list[dict[str, str]], model: str | None = None
    ) -> AsyncIterator[str]:
        """Send a streaming chat completion request and yield response chunks."""
        ...

    @abstractmethod
    async def vision(
        self, image_base64: str, prompt: str, model: str | None = None
    ) -> str:
        """Send an image + prompt to a vision model and return the response."""
        ...

    @abstractmethod
    async def embeddings(self, text: str, model: str | None = None) -> list[float]:
        """Generate embeddings for the given text."""
        ...
