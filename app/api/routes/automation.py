"""HTTP API used by automation platforms (n8n, Zapier, Make) and other
external systems to trigger AI actions programmatically — independent of
the Telegram webhook.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.schemas import (
    ChatRequest,
    ChatResponse,
    HistoryItem,
    HistoryResponse,
    SummarizeRequest,
    SummarizeResponse,
    TranslateRequest,
    TranslateResponse,
)
from app.container import Container, get_container
from app.core.exceptions import AIServiceError, AppError
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1", tags=["automation"])


def _get_container() -> Container:
    return get_container()


@router.post("/chat", response_model=ChatResponse)
async def api_chat(
    payload: ChatRequest,
    request: Request,
    container: Container = Depends(_get_container),
) -> ChatResponse:
    try:
        reply = await container.chat_service.get_reply(payload.user_id, payload.message)
    except AIServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if payload.deliver_to_telegram:
        bot_app = getattr(request.app.state, "telegram_app", None)
        if bot_app is not None:
            try:
                await bot_app.bot.send_message(chat_id=payload.user_id, text=reply)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to deliver message to Telegram: %s", exc)

    return ChatResponse(user_id=payload.user_id, reply=reply)


@router.post("/summarize", response_model=SummarizeResponse)
async def api_summarize(
    payload: SummarizeRequest, container: Container = Depends(_get_container)
) -> SummarizeResponse:
    try:
        result = await container.summarize_service.summarize(payload.text)
    except (ValueError, AppError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return SummarizeResponse(**result)


@router.post("/translate", response_model=TranslateResponse)
async def api_translate(
    payload: TranslateRequest, container: Container = Depends(_get_container)
) -> TranslateResponse:
    try:
        translated = await container.translate_service.translate(
            payload.text, payload.target_language
        )
    except (ValueError, AppError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return TranslateResponse(translated_text=translated)


@router.get("/history/{user_id}", response_model=HistoryResponse)
async def api_history(
    user_id: int, limit: int = 20, container: Container = Depends(_get_container)
) -> HistoryResponse:
    messages = await container.history_service.get_recent(user_id, limit=limit)
    return HistoryResponse(
        user_id=user_id,
        messages=[
            HistoryItem(role=m.role.value, content=m.content, created_at=m.created_at.isoformat())
            for m in messages
        ],
    )
