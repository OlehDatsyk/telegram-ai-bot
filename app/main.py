"""FastAPI application entrypoint.

Run with:
    uvicorn app.main:app --reload

Behavior depends on the ``USE_WEBHOOK`` setting:
- ``USE_WEBHOOK=true``  -> Telegram pushes updates to ``/webhook/telegram``.
  The bot's webhook URL is registered automatically on startup.
- ``USE_WEBHOOK=false`` -> the FastAPI server runs alongside the bot, but
  Telegram updates are NOT received here. Use ``run_polling.py`` instead
  for local development (see README.md / INSTRUCTION.md).
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import automation, health, webhook
from app.container import get_container
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.infrastructure.telegram.bot import build_application

setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    container = get_container()

    logger.info("Starting up %s (env=%s)", settings.app_name, settings.app_env)
    if not settings.automation_api_key and settings.app_env != "development":
        logger.warning(
            "AUTOMATION_API_KEY is not set: /api/v1/* accepts requests from anyone "
            "who can reach this server."
        )
    await container.database.init()

    telegram_app = None
    if settings.telegram_bot_token:
        telegram_app = build_application()
        await telegram_app.initialize()
        await telegram_app.start()
        app.state.telegram_app = telegram_app

        if settings.use_webhook and settings.telegram_webhook_url:
            webhook_url = settings.telegram_webhook_url.rstrip("/") + "/webhook/telegram"
            await telegram_app.bot.set_webhook(
                url=webhook_url,
                secret_token=settings.telegram_webhook_secret or None,
            )
            logger.info("Telegram webhook registered at %s", webhook_url)
        else:
            logger.info(
                "USE_WEBHOOK is false or no webhook URL set. "
                "Run `python run_polling.py` separately to receive Telegram updates."
            )
    else:
        logger.warning("TELEGRAM_BOT_TOKEN not set - Telegram integration disabled.")

    yield

    if telegram_app is not None:
        if settings.use_webhook:
            await telegram_app.bot.delete_webhook()
        await telegram_app.stop()
        await telegram_app.shutdown()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Telegram AI Bot API",
        description=(
            "HTTP API powering an AI Telegram bot. Exposes automation-friendly "
            "endpoints for chat, summarization, translation, and history, "
            "plus the Telegram webhook receiver."
        ),
        version=__version__,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.app_env == "development" else [],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(automation.router)
    app.include_router(webhook.router)

    return app


app = create_app()
