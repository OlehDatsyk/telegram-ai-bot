"""Translate service: translates arbitrary text using the AI client."""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.entities import ChatMessage, MessageRole
from app.domain.interfaces import AIClient
from app.services.prompt_templates import TRANSLATE_PROMPT_TEMPLATE

logger = get_logger(__name__)


class TranslateService:
    """Simple stateless translation use case."""

    def __init__(self, ai_client: AIClient) -> None:
        self._ai = ai_client

    async def translate(self, text: str, target_language: str) -> str:
        text = text.strip()
        if not text:
            raise ValueError("Text to translate must not be empty.")

        prompt = TRANSLATE_PROMPT_TEMPLATE.format(text=text, target_language=target_language)
        translated = await self._ai.generate_reply(
            [ChatMessage(role=MessageRole.USER, content=prompt)]
        )
        logger.info("Translated %d chars into %s", len(text), target_language)
        return translated
