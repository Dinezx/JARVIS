from __future__ import annotations

import json
import os
from dataclasses import dataclass

from jarvis.ai._shared import build_task_plan, parse_json_payload
from jarvis.ai.providers import AIProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import TaskPlan, UserRequest

try:  # pragma: no cover - optional dependency
    import ollama
except Exception:  # pragma: no cover - optional dependency scaffold
    ollama = None


@dataclass(slots=True)
class OllamaProvider(AIProvider):
    model: str
    base_url: str | None = None

    @classmethod
    def from_settings(cls, settings=None) -> "OllamaProvider | None":
        settings = settings or load_settings()
        if ollama is None:
            return None

        base_url = settings.provider.base_url or os.getenv("OLLAMA_BASE_URL") or "http://localhost:11434"
        default_model = os.getenv("OLLAMA_MODEL") or "llama3.1"
        model = default_model if settings.provider.name.strip().lower() not in {"ollama", "local-llm"} else settings.provider.model
        return cls(
            model=model,
            base_url=base_url,
        )

    async def understand(self, request: UserRequest) -> str:
        payload = await self._complete(
            system="Extract the user intent in JSON with key intent.",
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
            system="Summarize the request and plan in JSON with key response.",
            user=json.dumps(plan.model_dump(), indent=2, default=str),
        )
        if payload.get("error"):
            return f"Ollama unavailable: {payload['error']}"
        return str(payload.get("response", f"Planned {plan.intent} with {len(plan.steps)} step(s)."))

    async def _complete(self, *, system: str, user: str) -> dict:
        try:
            client = ollama.AsyncClient(host=self.base_url)
            response = await client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            content = response.get("message", {}).get("content", "")
            parsed = parse_json_payload(content)
            return parsed if parsed else {"error": "invalid JSON returned by Ollama"}
        except Exception as exc:
            return {"error": f"Ollama request failed: {exc}"}
