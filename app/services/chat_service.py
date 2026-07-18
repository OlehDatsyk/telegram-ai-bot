"""Chat service: the core "AI chat + conversation memory" use case."""

from __future__ import annotations

from collections.abc import AsyncIterator

from app.core.config import get_settings
from app.core.logging import get_logger
from app.domain.entities import ChatMessage, MessageRole
from app.domain.interfaces import AIClient, ConversationRepository, UserSettingsRepository
from app.services.prompt_templates import build_system_prompt

logger = get_logger(__name__)


class ChatService:
    """Combines stored conversation history with the AI client."""

    def __init__(
        self,
        ai_client: AIClient,
        conversation_repo: ConversationRepository,
        settings_repo: UserSettingsRepository,
    ) -> None:
        self._ai = ai_client
        self._conversations = conversation_repo
        self._settings_repo = settings_repo
        self._max_history = get_settings().max_history_messages

    async def _build_context(self, user_id: int, user_message: str) -> list[ChatMessage]:
        settings = await self._settings_repo.get(user_id)
        conversation = await self._conversations.get(user_id)
        system_prompt = build_system_prompt(settings.response_style, settings.language)

        context: list[ChatMessage] = [ChatMessage(role=MessageRole.SYSTEM, content=system_prompt)]
        context.extend(conversation.trimmed(self._max_history))
        context.append(ChatMessage(role=MessageRole.USER, content=user_message))
        return context

    async def get_reply(self, user_id: int, user_message: str) -> str:
        """Return a complete AI reply and persist both sides of the turn."""
        context = await self._build_context(user_id, user_message)
        reply = await self._ai.generate_reply(context)

        await self._conversations.append_message(
            user_id, ChatMessage(role=MessageRole.USER, content=user_message)
        )
        await self._conversations.append_message(
            user_id, ChatMessage(role=MessageRole.ASSISTANT, content=reply)
        )
        logger.info("Generated reply for user_id=%s (%d chars)", user_id, len(reply))
        return reply

    async def stream_reply(self, user_id: int, user_message: str) -> AsyncIterator[str]:
        """Yield the AI reply incrementally, persisting once complete."""
        context = await self._build_context(user_id, user_message)
        chunks: list[str] = []

        async for chunk in self._ai.stream_reply(context):
            chunks.append(chunk)
            yield chunk

        full_reply = "".join(chunks)
        await self._conversations.append_message(
            user_id, ChatMessage(role=MessageRole.USER, content=user_message)
        )
        await self._conversations.append_message(
            user_id, ChatMessage(role=MessageRole.ASSISTANT, content=full_reply)
        )
        logger.info("Streamed reply for user_id=%s (%d chars)", user_id, len(full_reply))
