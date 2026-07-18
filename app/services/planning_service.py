"""Planning service: turns a user goal into a concrete numbered plan.

Demonstrates a "planning" style prompt-engineering pattern, useful for
automation platforms (n8n/Zapier/Make) that want a structured breakdown of
a task before executing it.
"""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.entities import ChatMessage, MessageRole
from app.domain.interfaces import AIClient
from app.services.prompt_templates import PLANNING_PROMPT_TEMPLATE

logger = get_logger(__name__)


class PlanningService:
    """Generates short, actionable step-by-step plans."""

    def __init__(self, ai_client: AIClient) -> None:
        self._ai = ai_client

    async def create_plan(self, goal: str) -> str:
        goal = goal.strip()
        if not goal:
            raise ValueError("Goal must not be empty.")

        prompt = PLANNING_PROMPT_TEMPLATE.format(goal=goal)
        plan = await self._ai.generate_reply(
            [ChatMessage(role=MessageRole.USER, content=prompt)]
        )
        logger.info("Generated plan for goal of %d chars", len(goal))
        return plan
