from __future__ import annotations

import importlib
import json
import os
from dataclasses import dataclass
from typing import Any

from jarvis.ai.providers import AIProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import TaskPlan, TaskStep, UserRequest

try:  # pragma: no cover - optional dependency
    from openai import APIError, RateLimitError
except Exception:  # pragma: no cover - optional dependency scaffold
    APIError = Exception
    RateLimitError = Exception


@dataclass(slots=True)
class OpenAIProvider(AIProvider):
    client: Any
    model: str
    api_key_env: str
    base_url: str | None = None

    @classmethod
    def from_settings(cls, settings=None) -> "OpenAIProvider | None":
        settings = settings or load_settings()
        try:
            openai_module = importlib.import_module("openai")
            async_openai = getattr(openai_module, "AsyncOpenAI")
        except Exception:
            return None

        api_key = os.getenv(settings.provider.api_key_env)
        if not api_key:
            return None

        client = async_openai(api_key=api_key, base_url=settings.provider.base_url, max_retries=0)
        return cls(
            client=client,
            model=settings.provider.model,
            api_key_env=settings.provider.api_key_env,
            base_url=settings.provider.base_url,
        )

    async def understand(self, request: UserRequest) -> str:
        payload = await self._complete(
            system="Extract the user intent in a concise phrase.",
            user=request.text,
        )
        if payload.get("error"):
            return request.text.strip()
        return payload.get("intent", request.text.strip())

    async def plan(self, request: UserRequest) -> TaskPlan:
        payload = await self._complete(
            system=(
                "Return a JSON object with keys: request, intent, steps, risks. "
                "steps must be a list of objects with id, action, target, args, requires_confirmation. "
                "Only include actions that are safe to execute."
            ),
            user=request.text,
        )

        if payload.get("error"):
            return TaskPlan(request=request.text, intent="general_assistant", steps=[], risks=[f"provider error: {payload['error']}"])

        steps = [
            TaskStep(
                id=str(step.get("id", f"step-{index}")),
                action=str(step.get("action", "noop")),
                target=step.get("target"),
                args=step.get("args") or {},
                requires_confirmation=bool(step.get("requires_confirmation", False)),
            )
            for index, step in enumerate(payload.get("steps", []), start=1)
        ]

        return TaskPlan(
            request=payload.get("request", request.text),
            intent=payload.get("intent", "general_assistant"),
            steps=steps,
            risks=list(payload.get("risks", [])),
        )

    async def respond(self, request: UserRequest, plan: TaskPlan) -> str:
        payload = await self._complete(
            system="Summarize the request and plan in one concise sentence.",
            user=json.dumps(plan.model_dump(), indent=2, default=str),
        )
        if payload.get("error"):
            return f"OpenAI unavailable: {payload['error']}"
        return payload.get("response", f"Planned {plan.intent} with {len(plan.steps)} step(s).")

    async def _complete(self, *, system: str, user: str) -> dict:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return {"error": "invalid JSON returned by OpenAI"}
        except RateLimitError as exc:
            return {"error": f"quota/rate limit reached: {exc}"}
        except APIError as exc:
            return {"error": f"OpenAI API error: {exc}"}
        except Exception as exc:
            return {"error": f"OpenAI request failed: {exc}"}
