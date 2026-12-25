"""Centralized application configuration.

All runtime configuration is loaded from environment variables (and an
optional local ``.env`` file) using ``pydantic-settings``. Never hardcode
secrets in source code - see ``.env.example`` for the full list of
supported variables.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Strongly typed application settings.

    Values are read from environment variables first, falling back to the
    ``.env`` file in the project root if present.
    """

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application -------------------------------------------------
    app_env: str = Field(default="development", description="development|production")
    log_level: str = Field(default="INFO")
    app_name: str = Field(default="telegram-ai-bot")

    # --- Telegram ------------------------------------------------------
    telegram_bot_token: str = Field(default="", description="Token from @BotFather")
    telegram_webhook_url: str = Field(
        default="", description="Public HTTPS URL used in webhook mode"
    )
    telegram_webhook_secret: str = Field(
        default="", description="Secret token used to validate webhook requests"
    )
    use_webhook: bool = Field(default=False, description="If False, the bot uses long polling")
    admin_user_ids: str = Field(
        default="", description="Comma separated list of Telegram admin user IDs"
    )

    # --- OpenAI ----------------------------------------------------------
    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_model: str = Field(default="gpt-4.1-mini")
    openai_max_output_tokens: int = Field(default=800)
    openai_temperature: float = Field(default=0.7)

    # --- Database --------------------------------------------------------
    database_path: str = Field(default="data/bot.db")

    # --- API server --------------------------------------------------------
    api_host: str = Field(default="0.0.0.0")
    automation_api_key: str = Field(
        default="",
        description="If set, /api/v1/* requires it in the X-API-Key header",
    )
    api_port: int = Field(default=8000)

    # --- Conversation memory ------------------------------------------------
    max_history_messages: int = Field(
        default=20, description="Max number of past messages kept per user"
    )

    @field_validator("admin_user_ids")
    @classmethod
    def _normalize_admins(cls, value: str) -> str:
        return value.strip()

    @property
    def admin_ids(self) -> list[int]:
        """Parsed list of admin Telegram user IDs."""
        if not self.admin_user_ids:
            return []
        result: list[int] = []
        for raw in self.admin_user_ids.split(","):
            raw = raw.strip()
            if raw.isdigit():
                result.append(int(raw))
        return result

    @property
    def database_full_path(self) -> Path:
        path = Path(self.database_path)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton instance of :class:`Settings`."""
    return Settings()
