from __future__ import annotations

import pytest

from app.services.summarize_service import SummarizeService
from app.services.translate_service import TranslateService


@pytest.mark.asyncio
async def test_summarize_returns_structured_result(fake_ai_client):
    service = SummarizeService(fake_ai_client)

    result = await service.summarize("This is a sufficiently long piece of text to summarize.")

    assert result["topic"] == "Fake Topic"
    assert len(result["key_points"]) == 2


@pytest.mark.asyncio
async def test_summarize_rejects_short_text(fake_ai_client):
    service = SummarizeService(fake_ai_client)

    with pytest.raises(ValueError):
        await service.summarize("too short")


def test_format_for_telegram_includes_bullets():
    formatted = SummarizeService.format_for_telegram(
        {"topic": "Topic", "tldr": "Summary", "key_points": ["a", "b"]}
    )
    assert "• a" in formatted
    assert "• b" in formatted


@pytest.mark.asyncio
async def test_translate_returns_ai_output(fake_ai_client):
    service = TranslateService(fake_ai_client)

    result = await service.translate("Hello", "French")

    assert result.startswith("echo:")


@pytest.mark.asyncio
async def test_translate_rejects_empty_text(fake_ai_client):
    service = TranslateService(fake_ai_client)

    with pytest.raises(ValueError):
        await service.translate("   ", "French")
