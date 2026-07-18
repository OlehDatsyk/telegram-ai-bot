"""SQLite implementation of :class:`ConversationRepository`."""

from __future__ import annotations

from app.core.exceptions import RepositoryError
from app.core.logging import get_logger
from app.domain.entities import ChatMessage, Conversation, MessageRole
from app.domain.interfaces import ConversationRepository
from app.infrastructure.database.sqlite_client import Database

logger = get_logger(__name__)


class SQLiteConversationRepository(ConversationRepository):
    """Stores each message as a row keyed by ``user_id``."""

    def __init__(self, database: Database) -> None:
        self._db = database

    async def get(self, user_id: int) -> Conversation:
        try:
            async with self._db.connect() as conn:
                conn.row_factory = None
                cursor = await conn.execute(
                    "SELECT role, content, created_at FROM messages "
                    "WHERE user_id = ? ORDER BY id ASC",
                    (user_id,),
                )
                rows = await cursor.fetchall()
        except Exception as exc:  # noqa: BLE001
            raise RepositoryError(f"Failed to load conversation: {exc}") from exc

        conversation = Conversation(user_id=user_id)
        for role, content, created_at in rows:
            conversation.messages.append(
                ChatMessage(role=MessageRole(role), content=content, created_at=created_at)
            )
        return conversation

    async def append_message(self, user_id: int, message: ChatMessage) -> None:
        try:
            async with self._db.connect() as conn:
                await conn.execute(
                    "INSERT INTO messages (user_id, role, content, created_at) "
                    "VALUES (?, ?, ?, ?)",
                    (
                        user_id,
                        message.role.value,
                        message.content,
                        message.created_at.isoformat(),
                    ),
                )
                await conn.commit()
        except Exception as exc:  # noqa: BLE001
            raise RepositoryError(f"Failed to store message: {exc}") from exc

    async def clear(self, user_id: int) -> None:
        try:
            async with self._db.connect() as conn:
                await conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
                await conn.commit()
            logger.info("Cleared conversation history for user_id=%s", user_id)
        except Exception as exc:  # noqa: BLE001
            raise RepositoryError(f"Failed to clear conversation: {exc}") from exc
