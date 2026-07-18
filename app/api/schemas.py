"""Pydantic v2 request/response models for the public HTTP API.

These endpoints are primarily intended for automation platforms
(n8n / Zapier / Make) that want to trigger AI actions or push messages to
Telegram from an external workflow.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: int = Field(..., description="Telegram user ID to use for conversation memory")
    message: str = Field(..., min_length=1, max_length=8000)
    deliver_to_telegram: bool = Field(
        default=False, description="If true, also send the reply to the user via Telegram"
    )


class ChatResponse(BaseModel):
    user_id: int
    reply: str


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=20000)


class SummarizeResponse(BaseModel):
    tldr: str
    key_points: list[str]
    topic: str


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=8000)
    target_language: str = Field(..., min_length=2, max_length=32)


class TranslateResponse(BaseModel):
    translated_text: str


class HistoryItem(BaseModel):
    role: str
    content: str
    created_at: str


class HistoryResponse(BaseModel):
    user_id: int
    messages: list[HistoryItem]


class HealthResponse(BaseModel):
    status: str
    app_env: str
    version: str
