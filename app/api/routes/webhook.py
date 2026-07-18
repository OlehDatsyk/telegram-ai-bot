"""Telegram webhook endpoint.

Only used when ``USE_WEBHOOK=true``. In webhook mode, Telegram pushes
updates to this HTTPS endpoint instead of the bot polling Telegram's
servers. See README.md for a full comparison of the two modes.
"""

from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, Request
from telegram import Update

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(tags=["telegram"])


@router.post("/webhook/telegram")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict:
    settings = get_settings()

    if settings.telegram_webhook_secret:
        if x_telegram_bot_api_secret_token != settings.telegram_webhook_secret:
            logger.warning("Rejected webhook request with invalid secret token")
            raise HTTPException(status_code=401, detail="Invalid secret token")

    bot_app = getattr(request.app.state, "telegram_app", None)
    if bot_app is None:
        raise HTTPException(status_code=503, detail="Telegram application not initialized")

    data = await request.json()
    update = Update.de_json(data, bot_app.bot)
    await bot_app.process_update(update)
    return {"ok": True}
