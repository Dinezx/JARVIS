from __future__ import annotations

import json
import os
from dataclasses import dataclass

from jarvis.ai._shared import build_task_plan, parse_json_payload
from jarvis.ai.providers import AIProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import TaskPlan, UserRequest

try:  # pragma: no cover - optional dependency
    from anthropic import AsyncAnthropic
except Exception:  # pragma: no cover - optional dependency scaffold
    AsyncAnthropic = None


@dataclass(slots=True)
class AnthropicProvider(AIProvider):
    client: object
    model: str
    api_key_env: str
    base_url: str | None = None

    @classmethod
    def from_settings(cls, settings=None) -> "AnthropicProvider | None":
        settings = settings or load_settings()
        if AsyncAnthropic is None:
            return None

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return None

        client = AsyncAnthropic(api_key=api_key)
        default_model = os.getenv("ANTHROPIC_MODEL") or "claude-3-5-sonnet-latest"
        model = default_model if settings.provider.name.strip().lower() not in {"anthropic", "claude"} else settings.provider.model
        return cls(
            client=client,
            model=model,
            api_key_env="ANTHROPIC_API_KEY",
            base_url=settings.provider.base_url,
        )

    async def understand(self, request: UserRequest) -> str:
        payload = await self._complete(
            system="Extract the user intent in a concise phrase and return JSON {\"intent\": string}.",
            user=request.text,
        )
        if payload.get("error"):
            return request.text.strip()
        return str(payload.get("intent", request.text.strip()))

    async def plan(self, request: UserRequest) -> TaskPlan:
        payload = await self._complete(
            system=(
                "Return JSON with keys request, intent, steps, risks. "
                "Each step needs id, action, target, args, requires_confirmation."
            ),
            user=request.text,
        )
        if payload.get("error"):
            return TaskPlan(request=request.text, intent="general_assistant", steps=[], risks=[f"provider error: {payload['error']}"])
        return build_task_plan(payload, request.text)

    async def respond(self, request: UserRequest, plan: TaskPlan) -> str:
        payload = await self._complete(
            system="Summarize the request and plan in one concise sentence and return JSON {\"response\": string}.",
            user=json.dumps(plan.model_dump(), indent=2, default=str),
        )
        if payload.get("error"):
            return f"Anthropic unavailable: {payload['error']}"
        return str(payload.get("response", f"Planned {plan.intent} with {len(plan.steps)} step(s)."))

    async def _complete(self, *, system: str, user: str) -> dict:
        try:
            response = await self.client.messages.create(
                model=self.model,
                system=system,
                max_tokens=512,
                messages=[{"role": "user", "content": user}],
            )
            text = "".join(getattr(block, "text", "") for block in getattr(response, "content", []))
            parsed = parse_json_payload(text)
            return parsed if parsed else {"error": "invalid JSON returned by Anthropic"}
        except Exception as exc:
            return {"error": f"Anthropic request failed: {exc}"}
