"""Domain entities.

These are plain, framework-agnostic data structures representing the core
concepts of the application. They must never import from FastAPI,
python-telegram-bot, or the OpenAI SDK - that is what keeps the domain
layer independent (Clean Architecture).
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """Role of a message within a conversation."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    """A single message inside a conversation."""

    role: MessageRole
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Conversation(BaseModel):
    """The full message history for one Telegram user."""

    user_id: int
    messages: list[ChatMessage] = Field(default_factory=list)

    def add(self, role: MessageRole, content: str) -> None:
        self.messages.append(ChatMessage(role=role, content=content))

    def trimmed(self, max_messages: int) -> list[ChatMessage]:
        """Return only the most recent ``max_messages`` messages."""
        if max_messages <= 0:
            return []
        return self.messages[-max_messages:]


class ResponseStyle(str, Enum):
    """Tone/verbosity preference for AI replies."""

    CONCISE = "concise"
    BALANCED = "balanced"
    DETAILED = "detailed"


class UserSettings(BaseModel):
    """Per-user preferences."""

    user_id: int
    language: str = Field(default="en", description="ISO 639-1 preferred language")
    response_style: ResponseStyle = Field(default=ResponseStyle.BALANCED)
    streaming_enabled: bool = Field(default=True)


class UserRole(str, Enum):
    """Authorization role of a Telegram user within the bot."""

    MEMBER = "member"
    ADMIN = "admin"
