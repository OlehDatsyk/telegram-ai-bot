"""Conversation history service."""

from __future__ import annotations

from app.domain.entities import ChatMessage
from app.domain.interfaces import ConversationRepository


class HistoryService:
    """Reads and clears stored conversation history."""

    def __init__(self, conversation_repo: ConversationRepository) -> None:
        self._repo = conversation_repo

    async def get_recent(self, user_id: int, limit: int = 10) -> list[ChatMessage]:
        conversation = await self._repo.get(user_id)
        return conversation.trimmed(limit)

    async def clear(self, user_id: int) -> None:
        await self._repo.clear(user_id)

    @staticmethod
    def format_for_telegram(messages: list[ChatMessage]) -> str:
        if not messages:
            return "No conversation history yet. Send me a message with /chat to get started!"

        lines = []
        for msg in messages:
            speaker = "🧑 You" if msg.role.value == "user" else "🤖 Bot"
            snippet = msg.content if len(msg.content) <= 200 else msg.content[:200] + "..."
            lines.append(f"*{speaker}:* {snippet}")
        return "\n\n".join(lines)
