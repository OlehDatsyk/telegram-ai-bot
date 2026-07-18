"""Abstract interfaces (ports) that the domain layer depends on.

Concrete implementations live in ``app/infrastructure``. Nothing in this
file may import an infrastructure module — dependencies point inward, as
required by Clean Architecture.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any

from app.domain.entities import ChatMessage, Conversation, UserSettings


class ConversationRepository(ABC):
    """Persistence contract for conversation history."""

    @abstractmethod
    async def get(self, user_id: int) -> Conversation:
        """Return the conversation for a user, creating an empty one if new."""

    @abstractmethod
    async def append_message(self, user_id: int, message: ChatMessage) -> None:
        """Persist a single new message for a user."""

    @abstractmethod
    async def clear(self, user_id: int) -> None:
        """Delete all stored messages for a user."""


class UserSettingsRepository(ABC):
    """Persistence contract for per-user settings."""

    @abstractmethod
    async def get(self, user_id: int) -> UserSettings:
        """Return settings for a user, creating defaults if new."""

    @abstractmethod
    async def save(self, settings: UserSettings) -> None:
        """Persist updated settings for a user."""


class AIClient(ABC):
    """Contract for any AI text-generation backend."""

    @abstractmethod
    async def generate_reply(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
    ) -> str:
        """Generate a single, complete assistant reply."""

    @abstractmethod
    async def stream_reply(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
    ) -> AsyncIterator[str]:
        """Yield the assistant reply incrementally, chunk by chunk."""

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        json_schema: dict[str, Any],
        schema_name: str,
    ) -> dict[str, Any]:
        """Generate a JSON object constrained to ``json_schema``."""
