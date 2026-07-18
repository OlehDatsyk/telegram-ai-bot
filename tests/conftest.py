"""Shared pytest fixtures: in-memory fakes for domain interfaces.

Tests never hit the real OpenAI API or a real SQLite file, keeping the
suite fast, deterministic, and free of external dependencies.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import pytest

from app.domain.entities import ChatMessage, Conversation, UserSettings
from app.domain.interfaces import AIClient, ConversationRepository, UserSettingsRepository


class FakeAIClient(AIClient):
    """Deterministic stand-in for the OpenAI client."""

    def __init__(self) -> None:
        self.last_messages: list[ChatMessage] = []

    async def generate_reply(self, messages, *, temperature=None) -> str:
        self.last_messages = messages
        return f"echo: {messages[-1].content}"

    async def stream_reply(self, messages, *, temperature=None) -> AsyncIterator[str]:
        self.last_messages = messages
        for token in f"echo: {messages[-1].content}".split(" "):
            yield token + " "

    async def generate_structured(
        self, prompt: str, json_schema: dict[str, Any], schema_name: str
    ) -> dict[str, Any]:
        return {
            "tldr": "This is a fake summary.",
            "key_points": ["point one", "point two"],
            "topic": "Fake Topic",
        }


class InMemoryConversationRepository(ConversationRepository):
    def __init__(self) -> None:
        self._store: dict[int, Conversation] = {}

    async def get(self, user_id: int) -> Conversation:
        return self._store.setdefault(user_id, Conversation(user_id=user_id))

    async def append_message(self, user_id: int, message: ChatMessage) -> None:
        conversation = await self.get(user_id)
        conversation.messages.append(message)

    async def clear(self, user_id: int) -> None:
        self._store[user_id] = Conversation(user_id=user_id)


class InMemoryUserSettingsRepository(UserSettingsRepository):
    def __init__(self) -> None:
        self._store: dict[int, UserSettings] = {}

    async def get(self, user_id: int) -> UserSettings:
        existing = self._store.get(user_id)
        if existing is None:
            existing = UserSettings(user_id=user_id)
            self._store[user_id] = existing
        # Return a copy so callers mutating the result don't silently
        # mutate the stored record before calling save() — mirrors the
        # real SQLite repository, which always builds a fresh object.
        return existing.model_copy()


    async def save(self, settings: UserSettings) -> None:
        self._store[settings.user_id] = settings


@pytest.fixture
def fake_ai_client() -> FakeAIClient:
    return FakeAIClient()


@pytest.fixture
def conversation_repo() -> InMemoryConversationRepository:
    return InMemoryConversationRepository()


@pytest.fixture
def settings_repo() -> InMemoryUserSettingsRepository:
    return InMemoryUserSettingsRepository()
