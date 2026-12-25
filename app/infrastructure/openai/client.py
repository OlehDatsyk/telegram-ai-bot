"""OpenAI implementation of :class:`AIClient` using the Responses API.

The Responses API (``client.responses.create`` / ``client.responses.stream``)
is OpenAI's current recommended interface - it replaces the older
Chat Completions API for new integrations and natively supports
structured JSON output, streaming, and multi-turn context.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.exceptions import AIServiceError
from app.core.logging import get_logger
from app.domain.entities import ChatMessage, MessageRole
from app.domain.interfaces import AIClient

logger = get_logger(__name__)


def _to_input_items(messages: list[ChatMessage]) -> list[dict[str, Any]]:
    """Convert domain chat messages into Responses API ``input`` items."""
    role_map = {
        MessageRole.SYSTEM: "system",
        MessageRole.USER: "user",
        MessageRole.ASSISTANT: "assistant",
    }
    return [{"role": role_map[m.role], "content": m.content} for m in messages]


class OpenAIClient(AIClient):
    """Thin adapter around the official ``openai`` async SDK."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        self._model = model or settings.openai_model
        self._default_temperature = settings.openai_temperature
        self._max_output_tokens = settings.openai_max_output_tokens
        self._api_key = api_key or settings.openai_api_key
        # Built on first use: the SDK refuses to construct without a key, and a
        # missing key should surface as an AIServiceError from the call instead.
        self._client: AsyncOpenAI | None = None

    def _sdk(self) -> AsyncOpenAI:
        if self._client is None:
            if not self._api_key:
                raise AIServiceError("OPENAI_API_KEY is not configured")
            self._client = AsyncOpenAI(api_key=self._api_key)
        return self._client

    async def generate_reply(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
    ) -> str:
        try:
            response = await self._sdk().responses.create(
                model=self._model,
                input=_to_input_items(messages),
                temperature=temperature if temperature is not None else self._default_temperature,
                max_output_tokens=self._max_output_tokens,
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("OpenAI generate_reply failed")
            raise AIServiceError(f"AI generation failed: {exc}") from exc

        text = getattr(response, "output_text", None)
        if not text:
            raise AIServiceError("AI provider returned an empty response")
        return text

    async def stream_reply(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
    ) -> AsyncIterator[str]:
        try:
            async with self._sdk().responses.stream(
                model=self._model,
                input=_to_input_items(messages),
                temperature=temperature if temperature is not None else self._default_temperature,
                max_output_tokens=self._max_output_tokens,
            ) as stream:
                async for event in stream:
                    if event.type == "response.output_text.delta":
                        yield event.delta
                    elif event.type == "response.error":
                        raise AIServiceError(str(event.error))
        except AIServiceError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.exception("OpenAI stream_reply failed")
            raise AIServiceError(f"AI streaming failed: {exc}") from exc

    async def generate_structured(
        self,
        prompt: str,
        json_schema: dict[str, Any],
        schema_name: str,
    ) -> dict[str, Any]:
        try:
            response = await self._sdk().responses.create(
                model=self._model,
                input=[{"role": "user", "content": prompt}],
                text={
                    "format": {
                        "type": "json_schema",
                        "name": schema_name,
                        "schema": json_schema,
                        "strict": True,
                    }
                },
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("OpenAI generate_structured failed")
            raise AIServiceError(f"Structured generation failed: {exc}") from exc

        text = getattr(response, "output_text", None)
        if not text:
            raise AIServiceError("AI provider returned an empty structured response")

        import json

        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise AIServiceError(f"AI returned invalid JSON: {exc}") from exc
