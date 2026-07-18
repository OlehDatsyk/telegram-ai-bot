"""Run the Telegram bot in long-polling mode.

This is the simplest way to run the bot locally: no public URL, no
webhook configuration, no reverse proxy. Telegram is polled for new
updates instead of pushing them to you.

Usage:
    python run_polling.py

For production, consider webhook mode instead (see README.md) and run
the FastAPI app with ``uvicorn app.main:app``.
"""

from __future__ import annotations

import asyncio

from app.container import get_container
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.infrastructure.telegram.bot import build_application


async def _init_database() -> None:
    container = get_container()
    await container.database.init()


def main() -> None:
    setup_logging()
    logger = get_logger("run_polling")

    settings = get_settings()
    if not settings.telegram_bot_token:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and fill it in."
        )
    if not settings.openai_api_key:
        logger.warning(
            "OPENAI_API_KEY is not set — AI features will fail until you configure it."
        )

    asyncio.run(_init_database())

    logger.info("Starting bot in POLLING mode. Press Ctrl+C to stop.")
    application = build_application()
    application.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
