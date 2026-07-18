"""Prompt templates used across the application.

Centralizing prompts here makes them easy to review, version, and tune
without touching business logic — a common prompt-engineering best
practice.
"""

from __future__ import annotations

from app.domain.entities import ResponseStyle

BASE_SYSTEM_PROMPT = (
    "You are a helpful, friendly AI assistant integrated into a Telegram bot. "
    "Reply using Telegram-compatible Markdown (use *bold*, _italic_, `code`, "
    "and fenced code blocks where helpful). Keep answers accurate and to the "
    "point, and say clearly when you are not sure about something."
)

STYLE_INSTRUCTIONS: dict[ResponseStyle, str] = {
    ResponseStyle.CONCISE: "Keep replies very short — 1 to 3 sentences whenever possible.",
    ResponseStyle.BALANCED: "Keep replies clear and moderately detailed.",
    ResponseStyle.DETAILED: "Provide thorough, well-structured, in-depth replies.",
}


def build_system_prompt(style: ResponseStyle, language: str) -> str:
    """Compose the final system prompt for a chat turn."""
    style_instruction = STYLE_INSTRUCTIONS.get(style, STYLE_INSTRUCTIONS[ResponseStyle.BALANCED])
    language_instruction = (
        f"Always reply in the user's preferred language: '{language}', "
        "unless the user explicitly asks for another language."
    )
    return f"{BASE_SYSTEM_PROMPT}\n{style_instruction}\n{language_instruction}"


SUMMARIZE_PROMPT_TEMPLATE = (
    "Summarize the following text for a busy reader. Produce:\n"
    "1. A one-sentence TL;DR.\n"
    "2. 3-5 bullet points with the key facts.\n"
    "Use Telegram Markdown formatting.\n\n"
    "TEXT:\n\"\"\"\n{text}\n\"\"\""
)

TRANSLATE_PROMPT_TEMPLATE = (
    "Translate the following text into {target_language}. "
    "Preserve tone and meaning. Return only the translated text, "
    "with no extra commentary.\n\nTEXT:\n\"\"\"\n{text}\n\"\"\""
)

PLANNING_PROMPT_TEMPLATE = (
    "Break the following user goal into a short, numbered, actionable plan "
    "(3-7 steps). Be concrete and practical.\n\nGOAL:\n\"\"\"\n{goal}\n\"\"\""
)

# JSON schema used for the /summarize structured-output mode.
SUMMARY_JSON_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "tldr": {"type": "string", "description": "One sentence summary"},
        "key_points": {
            "type": "array",
            "items": {"type": "string"},
            "description": "3 to 5 bullet points",
        },
        "topic": {"type": "string", "description": "Short topic label"},
    },
    "required": ["tldr", "key_points", "topic"],
    "additionalProperties": False,
}
