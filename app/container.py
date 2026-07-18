"""Composition root: wires infrastructure implementations into services.

This is the single place in the codebase where concrete infrastructure
classes are instantiated and handed to the framework-agnostic services —
everything else depends only on the abstract interfaces in
``app.domain.interfaces``.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.domain.interfaces import AIClient, ConversationRepository, UserSettingsRepository
from app.infrastructure.database.conversation_repository import SQLiteConversationRepository
from app.infrastructure.database.settings_repository import SQLiteUserSettingsRepository
from app.infrastructure.database.sqlite_client import get_database
from app.infrastructure.openai.client import OpenAIClient
from app.services.chat_service import ChatService
from app.services.history_service import HistoryService
from app.services.planning_service import PlanningService
from app.services.settings_service import SettingsService
from app.services.summarize_service import SummarizeService
from app.services.translate_service import TranslateService


class Container:
    """Lazily builds and caches every service/repository used by the app."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._database = get_database()
        self._ai_client: AIClient | None = None
        self._conversation_repo: ConversationRepository | None = None
        self._settings_repo: UserSettingsRepository | None = None

    @property
    def database(self):
        return self._database

    @property
    def ai_client(self) -> AIClient:
        if self._ai_client is None:
            self._ai_client = OpenAIClient()
        return self._ai_client

    @property
    def conversation_repo(self) -> ConversationRepository:
        if self._conversation_repo is None:
            self._conversation_repo = SQLiteConversationRepository(self._database)
        return self._conversation_repo

    @property
    def settings_repo(self) -> UserSettingsRepository:
        if self._settings_repo is None:
            self._settings_repo = SQLiteUserSettingsRepository(self._database)
        return self._settings_repo

    @property
    def chat_service(self) -> ChatService:
        return ChatService(self.ai_client, self.conversation_repo, self.settings_repo)

    @property
    def summarize_service(self) -> SummarizeService:
        return SummarizeService(self.ai_client)

    @property
    def translate_service(self) -> TranslateService:
        return TranslateService(self.ai_client)

    @property
    def settings_service(self) -> SettingsService:
        return SettingsService(self.settings_repo)

    @property
    def history_service(self) -> HistoryService:
        return HistoryService(self.conversation_repo)

    @property
    def planning_service(self) -> PlanningService:
        return PlanningService(self.ai_client)


@lru_cache
def get_container() -> Container:
    """Return the process-wide :class:`Container` singleton."""
    return Container()
