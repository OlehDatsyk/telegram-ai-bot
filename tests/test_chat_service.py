from __future__ import annotations

import pytest

from app.services.chat_service import ChatService


@pytest.mark.asyncio
async def test_get_reply_persists_both_turns(fake_ai_client, conversation_repo, settings_repo):
    service = ChatService(fake_ai_client, conversation_repo, settings_repo)

    reply = await service.get_reply(user_id=1, user_message="Hello there")

    assert reply == "echo: Hello there"
    conversation = await conversation_repo.get(1)
    assert len(conversation.messages) == 2
    assert conversation.messages[0].content == "Hello there"
    assert conversation.messages[1].content == reply


@pytest.mark.asyncio
async def test_stream_reply_yields_and_persists(fake_ai_client, conversation_repo, settings_repo):
    service = ChatService(fake_ai_client, conversation_repo, settings_repo)

    chunks = [chunk async for chunk in service.stream_reply(user_id=2, user_message="Hi")]

    assert "".join(chunks).strip() == "echo: Hi"
    conversation = await conversation_repo.get(2)
    assert len(conversation.messages) == 2


@pytest.mark.asyncio
async def test_context_includes_history(fake_ai_client, conversation_repo, settings_repo):
    service = ChatService(fake_ai_client, conversation_repo, settings_repo)

    await service.get_reply(user_id=3, user_message="first message")
    await service.get_reply(user_id=3, user_message="second message")

    # The fake client records the last set of messages it was given.
    contents = [m.content for m in fake_ai_client.last_messages]
    assert "first message" in contents
    assert "second message" in contents
