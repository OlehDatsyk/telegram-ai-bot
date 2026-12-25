"""OpenAIClient against the real ``openai`` SDK, with HTTP mocked.

The other tests replace the AI client with a fake, so they could not notice
that the pinned SDK lacked ``client.responses``. These tests build the real
``AsyncOpenAI`` client on an ``httpx.MockTransport`` that answers like the
Responses API, so they fail if the installed SDK cannot make these calls.
"""

from __future__ import annotations

import json

import httpx
import pytest
from openai import AsyncOpenAI

from app.core.exceptions import AIServiceError
from app.domain.entities import ChatMessage, MessageRole
from app.infrastructure.openai.client import OpenAIClient


def _response(text: str) -> dict:
    return {
        "id": "resp_1",
        "object": "response",
        "created_at": 0,
        "model": "gpt-4.1-mini",
        "status": "completed",
        "output": [
            {
                "type": "message",
                "id": "msg_1",
                "role": "assistant",
                "status": "completed",
                "content": [{"type": "output_text", "text": text, "annotations": []}],
            }
        ],
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def _sse(events: list[dict]) -> bytes:
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def _client(handler) -> tuple[OpenAIClient, list[dict]]:
    sent: list[dict] = []

    def record(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/responses"
        sent.append(json.loads(request.content))
        return handler(request)

    client = OpenAIClient(api_key="sk-test", model="gpt-4.1-mini")
    client._client = AsyncOpenAI(
        api_key="sk-test",
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(record)),
        max_retries=0,
    )
    return client, sent


MESSAGES = [
    ChatMessage(role=MessageRole.SYSTEM, content="Be brief."),
    ChatMessage(role=MessageRole.USER, content="Hi"),
]


async def test_generate_reply_uses_responses_api():
    client, sent = _client(lambda _r: httpx.Response(200, json=_response("Hello there!")))

    assert await client.generate_reply(MESSAGES) == "Hello there!"
    assert sent[0]["model"] == "gpt-4.1-mini"
    assert sent[0]["input"] == [
        {"role": "system", "content": "Be brief."},
        {"role": "user", "content": "Hi"},
    ]


async def test_generate_structured_parses_json_output():
    client, sent = _client(lambda _r: httpx.Response(200, json=_response('{"summary": "ok"}')))

    result = await client.generate_structured("Summarise", {"type": "object"}, "summary")

    assert result == {"summary": "ok"}
    assert sent[0]["text"]["format"]["type"] == "json_schema"
    assert sent[0]["text"]["format"]["name"] == "summary"


async def test_stream_reply_yields_text_deltas():
    events = [
        {
            "type": "response.created",
            "sequence_number": 0,
            "response": {**_response(""), "status": "in_progress", "output": []},
        },
        {
            "type": "response.output_item.added",
            "sequence_number": 1,
            "output_index": 0,
            "item": {
                "type": "message",
                "id": "msg_1",
                "role": "assistant",
                "status": "in_progress",
                "content": [],
            },
        },
        {
            "type": "response.content_part.added",
            "sequence_number": 2,
            "item_id": "msg_1",
            "output_index": 0,
            "content_index": 0,
            "part": {"type": "output_text", "text": "", "annotations": []},
        },
        {
            "type": "response.output_text.delta",
            "sequence_number": 3,
            "item_id": "msg_1",
            "output_index": 0,
            "content_index": 0,
            "delta": "Hel",
        },
        {
            "type": "response.output_text.delta",
            "sequence_number": 4,
            "item_id": "msg_1",
            "output_index": 0,
            "content_index": 0,
            "delta": "lo",
        },
        {"type": "response.completed", "sequence_number": 5, "response": _response("Hello")},
    ]
    client, _sent = _client(
        lambda _r: httpx.Response(
            200, content=_sse(events), headers={"content-type": "text/event-stream"}
        )
    )

    chunks = [chunk async for chunk in client.stream_reply(MESSAGES)]

    assert "".join(chunks) == "Hello"


async def test_api_error_becomes_ai_service_error():
    client, _sent = _client(
        lambda _r: httpx.Response(
            401, json={"error": {"message": "Incorrect API key", "type": "invalid_request_error"}}
        )
    )

    with pytest.raises(AIServiceError, match="AI generation failed"):
        await client.generate_reply(MESSAGES)


async def test_missing_api_key_becomes_ai_service_error():
    client = OpenAIClient(api_key="sk-test")
    client._api_key = ""

    with pytest.raises(AIServiceError, match="OPENAI_API_KEY is not configured"):
        await client.generate_reply(MESSAGES)
