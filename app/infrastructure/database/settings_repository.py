"""SQLite implementation of :class:`UserSettingsRepository`."""

from __future__ import annotations

from app.core.exceptions import RepositoryError
from app.domain.entities import ResponseStyle, UserSettings
from app.domain.interfaces import UserSettingsRepository
from app.infrastructure.database.sqlite_client import Database


class SQLiteUserSettingsRepository(UserSettingsRepository):
    """Stores one row per user in the ``user_settings`` table."""

    def __init__(self, database: Database) -> None:
        self._db = database

    async def get(self, user_id: int) -> UserSettings:
        try:
            async with self._db.connect() as conn:
                cursor = await conn.execute(
                    "SELECT language, response_style, streaming_enabled "
                    "FROM user_settings WHERE user_id = ?",
                    (user_id,),
                )
                row = await cursor.fetchone()
        except Exception as exc:  # noqa: BLE001
            raise RepositoryError(f"Failed to load settings: {exc}") from exc

        if row is None:
            return UserSettings(user_id=user_id)

        language, response_style, streaming_enabled = row
        return UserSettings(
            user_id=user_id,
            language=language,
            response_style=ResponseStyle(response_style),
            streaming_enabled=bool(streaming_enabled),
        )

    async def save(self, settings: UserSettings) -> None:
        try:
            async with self._db.connect() as conn:
                await conn.execute(
                    """
                    INSERT INTO user_settings (user_id, language, response_style, streaming_enabled)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                        language = excluded.language,
                        response_style = excluded.response_style,
                        streaming_enabled = excluded.streaming_enabled
                    """,
                    (
                        settings.user_id,
                        settings.language,
                        settings.response_style.value,
                        int(settings.streaming_enabled),
                    ),
                )
                await conn.commit()
        except Exception as exc:  # noqa: BLE001
            raise RepositoryError(f"Failed to save settings: {exc}") from exc
