"""OpenRouter AI provider implementation."""

import asyncio
import json
import logging
from collections.abc import AsyncIterator

import httpx

from app.ai.providers.base import BaseProvider
from app.config import settings

logger = logging.getLogger(__name__)

_OPENROUTER_URL = "https://openrouter.ai/api/v1"
_MAX_RETRIES = 3
_RETRY_DELAY = 1.0


class OpenRouterProvider(BaseProvider):
    """OpenRouter provider using the OpenAI-compatible API."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or settings.ai_api_key
        if not self._api_key:
            raise ValueError(
                "OpenRouter API key is required. Set AI_API_KEY in your .env file."
            )
        self._client = httpx.AsyncClient(
            base_url=_OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            timeout=120.0,
        )

    async def _post_with_retry(self, payload: dict) -> dict:
        """POST to OpenRouter with retry on rate-limit or server errors."""
        for attempt in range(_MAX_RETRIES):
            try:
                resp = await self._client.post("/chat/completions", json=payload)
                if resp.status_code == 429:
                    wait = _RETRY_DELAY * (2 ** attempt)
                    logger.warning("OpenRouter rate limited, retrying in %.1fs", wait)
                    await asyncio.sleep(wait)
                    continue
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPStatusError as exc:
                if exc.response.status_code >= 500 and attempt < _MAX_RETRIES - 1:
                    wait = _RETRY_DELAY * (2 ** attempt)
                    logger.warning(
                        "OpenRouter server error %s, retrying in %.1fs",
                        exc.response.status_code, wait,
                    )
                    await asyncio.sleep(wait)
                    continue
                raise
        raise RuntimeError("OpenRouter: max retries exceeded")

    async def chat(
        self, messages: list[dict[str, str]], model: str | None = None
    ) -> str:
        """Send a chat completion request."""
        payload = {
            "model": model or settings.ai_model,
            "messages": messages,
        }
        data = await self._post_with_retry(payload)
        return data["choices"][0]["message"]["content"]

    async def chat_stream(
        self, messages: list[dict[str, str]], model: str | None = None
    ) -> Iterator[str]:
        """Send a streaming chat completion request."""
        payload = {
            "model": model or settings.ai_model,
            "messages": messages,
            "stream": True,
        }
        async with self._client.stream(
            "POST", "/chat/completions", json=payload
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    chunk = line[6:]
                    try:
                        obj = json.loads(chunk)
                        delta = obj["choices"][0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue

    async def vision(
        self, image_base64: str, prompt: str, model: str | None = None
    ) -> str:
        """Send an image + prompt to a vision model."""
        payload = {
            "model": model or settings.ai_vision_model or settings.ai_model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            },
                        },
                    ],
                }
            ],
        }
        data = await self._post_with_retry(payload)
        return data["choices"][0]["message"]["content"]

    async def embeddings(self, text: str, model: str | None = None) -> list[float]:
        """Generate text embeddings."""
        payload = {
            "model": model or "text-embedding-3-small",
            "input": text,
        }
        resp = await self._client.post("/embeddings", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["data"][0]["embedding"]
