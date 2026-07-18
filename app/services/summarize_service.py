"""Summarize service: turns long text into a structured summary."""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.interfaces import AIClient
from app.services.prompt_templates import SUMMARIZE_PROMPT_TEMPLATE, SUMMARY_JSON_SCHEMA

logger = get_logger(__name__)

MIN_LENGTH_CHARS = 20


class SummarizeService:
    """Produces a structured (TL;DR + bullet points) summary of text."""

    def __init__(self, ai_client: AIClient) -> None:
        self._ai = ai_client

    async def summarize(self, text: str) -> dict:
        text = text.strip()
        if len(text) < MIN_LENGTH_CHARS:
            raise ValueError("Text is too short to summarize meaningfully.")

        prompt = SUMMARIZE_PROMPT_TEMPLATE.format(text=text)
        result = await self._ai.generate_structured(
            prompt=prompt,
            json_schema=SUMMARY_JSON_SCHEMA,
            schema_name="summary",
        )
        logger.info("Summarized text of %d chars", len(text))
        return result

    @staticmethod
    def format_for_telegram(summary: dict) -> str:
        """Render the structured summary as Telegram Markdown."""
        bullets = "\n".join(f"• {point}" for point in summary.get("key_points", []))
        topic = summary.get("topic", "Summary")
        tldr = summary.get("tldr", "")
        return f"*{topic}*\n\n_TL;DR:_ {tldr}\n\n{bullets}"
