"""Builds the python-telegram-bot ``Application`` and registers handlers."""

from __future__ import annotations

from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
)

from app.core.config import get_settings
from app.core.logging import get_logger
from app.infrastructure.telegram import handlers

logger = get_logger(__name__)


def build_application() -> Application:
    """Construct and configure the Telegram ``Application`` instance."""
    settings = get_settings()
    if not settings.telegram_bot_token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not set. Add it to your .env file "
            "(see .env.example)."
        )

    application = ApplicationBuilder().token(settings.telegram_bot_token).build()

    application.add_handler(CommandHandler("start", handlers.start_command))
    application.add_handler(CommandHandler("help", handlers.help_command))
    application.add_handler(CommandHandler("chat", handlers.chat_command))
    application.add_handler(CommandHandler("summarize", handlers.summarize_command))
    application.add_handler(CommandHandler("translate", handlers.translate_command))
    application.add_handler(CommandHandler("settings", handlers.settings_command))
    application.add_handler(CommandHandler("history", handlers.history_command))
    application.add_handler(CommandHandler("clear", handlers.clear_command))
    application.add_handler(CommandHandler("plan", handlers.plan_command))
    application.add_handler(CommandHandler("stats", handlers.stats_command))
    application.add_handler(CommandHandler("broadcast", handlers.broadcast_command))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.plain_message_handler)
    )

    application.add_error_handler(handlers.error_handler)

    logger.info("Telegram application built with %d handlers", len(application.handlers[0]))
    return application
