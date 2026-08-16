from __future__ import annotations

from dataclasses import dataclass

from jarvis.ai.providers import AIProvider
from jarvis.models.schemas import TaskPlan, UserRequest
from jarvis.planner.planner import RuleBasedPlanner


@dataclass(slots=True)
class StubAIProvider(AIProvider):
    planner: RuleBasedPlanner = RuleBasedPlanner()

    async def understand(self, request: UserRequest) -> str:
        return request.text.strip()

    async def plan(self, request: UserRequest) -> TaskPlan:
        return await self.planner.create_plan(request)

    async def respond(self, request: UserRequest, plan: TaskPlan) -> str:
        if plan.steps:
            step_summary = ", ".join(step.action for step in plan.steps)
        else:
            step_summary = "no actions required"
        return f"Understood: {request.text}. Plan: {plan.intent}. Steps: {step_summary}."
