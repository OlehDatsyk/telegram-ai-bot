"""User settings service."""

from __future__ import annotations

from app.domain.entities import ResponseStyle, UserSettings
from app.domain.interfaces import UserSettingsRepository


class SettingsService:
    """Reads and updates per-user preferences."""

    def __init__(self, settings_repo: UserSettingsRepository) -> None:
        self._repo = settings_repo

    async def get_settings(self, user_id: int) -> UserSettings:
        return await self._repo.get(user_id)

    async def set_language(self, user_id: int, language: str) -> UserSettings:
        settings = await self._repo.get(user_id)
        settings.language = language.strip().lower()
        await self._repo.save(settings)
        return settings

    async def set_style(self, user_id: int, style: ResponseStyle) -> UserSettings:
        settings = await self._repo.get(user_id)
        settings.response_style = style
        await self._repo.save(settings)
        return settings

    async def toggle_streaming(self, user_id: int) -> UserSettings:
        settings = await self._repo.get(user_id)
        settings.streaming_enabled = not settings.streaming_enabled
        await self._repo.save(settings)
        return settings
