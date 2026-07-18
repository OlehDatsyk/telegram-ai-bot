from __future__ import annotations

import pytest

from app.domain.entities import ChatMessage, MessageRole, ResponseStyle
from app.services.history_service import HistoryService
from app.services.settings_service import SettingsService


@pytest.mark.asyncio
async def test_set_language_persists(settings_repo):
    service = SettingsService(settings_repo)

    updated = await service.set_language(1, "FR")

    assert updated.language == "fr"
    stored = await settings_repo.get(1)
    assert stored.language == "fr"


@pytest.mark.asyncio
async def test_set_style_persists(settings_repo):
    service = SettingsService(settings_repo)

    updated = await service.set_style(1, ResponseStyle.DETAILED)

    assert updated.response_style == ResponseStyle.DETAILED


@pytest.mark.asyncio
async def test_toggle_streaming_flips_value(settings_repo):
    service = SettingsService(settings_repo)

    first = await service.toggle_streaming(1)
    second = await service.toggle_streaming(1)

    assert first.streaming_enabled != second.streaming_enabled


@pytest.mark.asyncio
async def test_history_clear_removes_messages(conversation_repo):
    await conversation_repo.append_message(
        1, ChatMessage(role=MessageRole.USER, content="hi")
    )
    service = HistoryService(conversation_repo)

    await service.clear(1)

    messages = await service.get_recent(1)
    assert messages == []


def test_format_for_telegram_handles_empty_history():
    formatted = HistoryService.format_for_telegram([])
    assert "No conversation history" in formatted
