"""Ollama AI provider implementation (local fallback)."""

import json
import logging
from collections.abc import AsyncIterator

import httpx

from app.ai.providers.base import BaseProvider
from app.config import settings

logger = logging.getLogger(__name__)


class OllamaProvider(BaseProvider):
    """Ollama provider for local AI inference."""

    def __init__(self, base_url: str | None = None):
        self._base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=300.0,
        )

    async def chat(
        self, messages: list[dict[str, str]], model: str | None = None
    ) -> str:
        """Send a chat completion request to Ollama."""
        payload = {
            "model": model or settings.ollama_chat_model,
            "messages": messages,
            "stream": False,
        }
        resp = await self._client.post("/api/chat", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"]

    async def chat_stream(
        self, messages: list[dict[str, str]], model: str | None = None
    ) -> AsyncIterator[str]:
        """Send a streaming chat completion request to Ollama."""
        payload = {
            "model": model or settings.ollama_chat_model,
            "messages": messages,
            "stream": True,
        }
        async with self._client.stream("POST", "/api/chat", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line:
                    try:
                        obj = json.loads(line)
                        content = obj.get("message", {}).get("content", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue

    async def vision(
        self, image_base64: str, prompt: str, model: str | None = None
    ) -> str:
        """Send an image + prompt to an Ollama vision model."""
        payload = {
            "model": model or settings.ollama_vision_model,
            "prompt": prompt,
            "images": [image_base64],
            "stream": False,
        }
        resp = await self._client.post("/api/generate", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["response"]

    async def embeddings(self, text: str, model: str | None = None) -> list[float]:
        """Generate text embeddings via Ollama."""
        payload = {
            "model": model or settings.ollama_chat_model,
            "prompt": text,
        }
        resp = await self._client.post("/api/embeddings", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["embedding"]
