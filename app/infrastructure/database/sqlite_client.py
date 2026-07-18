"""SQLite connection management and schema bootstrap.

A single lightweight SQLite file is used for storage (see
``Settings.database_path``). ``aiosqlite`` provides a fully async API so it
integrates cleanly with FastAPI and python-telegram-bot's asyncio event
loop.
"""

from __future__ import annotations

import aiosqlite

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_messages_user_id ON messages(user_id);

CREATE TABLE IF NOT EXISTS user_settings (
    user_id INTEGER PRIMARY KEY,
    language TEXT NOT NULL DEFAULT 'en',
    response_style TEXT NOT NULL DEFAULT 'balanced',
    streaming_enabled INTEGER NOT NULL DEFAULT 1
);
"""


class Database:
    """Thin wrapper providing a shared aiosqlite connection factory."""

    def __init__(self, db_path: str | None = None) -> None:
        settings = get_settings()
        self._path = db_path or str(settings.database_full_path)

    async def init(self) -> None:
        """Create tables if they do not already exist."""
        async with aiosqlite.connect(self._path) as conn:
            await conn.executescript(SCHEMA)
            await conn.commit()
        logger.info("Database initialized at %s", self._path)

    def connect(self) -> aiosqlite.Connection:
        """Return a new connection (use as an async context manager)."""
        return aiosqlite.connect(self._path)


_database: Database | None = None


def get_database() -> Database:
    """Return the process-wide :class:`Database` singleton."""
    global _database
    if _database is None:
        _database = Database()
    return _database
