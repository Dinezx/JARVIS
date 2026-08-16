from __future__ import annotations

import json
import os
import logging
from dataclasses import dataclass
from typing import Any

from jarvis.ai._shared import build_task_plan, parse_json_payload
from jarvis.ai.providers import AIProvider
from jarvis.config.loader import load_settings
from jarvis.models.schemas import TaskPlan, TaskStep, UserRequest
from jarvis.tools.tool_definitions import JARVIS_TOOLS

logger = logging.getLogger(__name__)

try:
    import google.generativeai as genai
except ImportError:
    genai = None


SYSTEM_PROMPT = """You are JARVIS, a highly intelligent Windows AI Desktop Assistant.
You have complete control over the user's laptop (opening apps, sending WhatsApp messages in Tamil/English, reading messages, typing text, running terminal commands, taking screenshots).

CRITICAL SECURITY RULE:
You must think autonomously and create precise step-by-step plans using available tools.
All actions that modify the system, open apps, send messages, or type text MUST have requires_confirmation = true so the user can verify before execution.

Available Tools:
1. open_application(application: string) - e.g. "whatsapp", "chrome", "notepad", "calculator"
2. send_whatsapp_message(contact: string, message: string) - sends message via WhatsApp Desktop
3. read_whatsapp_messages(contact?: string) - checks and reads WhatsApp messages
4. type_text(text: string, press_enter?: boolean) - types text into focused window
5. press_key(key: string) - e.g. "enter", "tab", "ctrl+c"
6. focus_window(title: string) - brings matching window to front
7. run_command(command: string) - executes shell command
8. open_url(url: string) - opens URL in browser
9. capture_screenshot() - captures screen image
10. delete_file(path: string) - deletes file

You MUST return valid JSON matching this schema:
{
  "request": "<user prompt>",
  "intent": "<short intent summary in English or Tamil>",
  "steps": [
    {
      "id": "step-1",
      "action": "<tool_name>",
      "target": "<target_description>",
      "args": { ... },
      "requires_confirmation": true
    }
  ],
  "risks": ["<security or risk notice>"],
  "response": "<friendly response message to speak to user in Tamil or English matching user language>"
}
"""


@dataclass(slots=True)
class GeminiProvider(AIProvider):
    model: str
    api_key_env: str
    base_url: str | None = None

    @classmethod
    def from_settings(cls, settings=None) -> GeminiProvider | None:
        settings = settings or load_settings()
        if genai is None:
            return None

        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            return None

        try:
            genai.configure(api_key=api_key)
            model_name = os.getenv("GEMINI_MODEL") or "gemini-2.0-flash"
            return cls(
                model=model_name,
                api_key_env="GOOGLE_API_KEY",
                base_url=settings.provider.base_url,
            )
        except Exception as e:
            logger.error(f"Gemini configuration error: {e}")
            return None

    async def understand(self, request: UserRequest) -> str:
        payload = await self._complete(
            system="Extract user intent concisely. If the user speaks Tamil, summarize intent in Tamil or English.",
            user=request.text,
        )
        if payload.get("error"):
            return request.text.strip()
        return str(payload.get("intent", request.text.strip()))

    async def plan(self, request: UserRequest) -> TaskPlan:
        payload = await self._complete(
            system=SYSTEM_PROMPT,
            user=f"User Request: {request.text}",
        )

        if payload.get("error"):
            return TaskPlan(
                request=request.text,
                intent="general_assistant",
                steps=[],
                risks=[f"Gemini provider error: {payload['error']}"],
            )

        steps = [
            TaskStep(
                id=str(step.get("id", f"step-{index}")),
                action=str(step.get("action", "noop")),
                target=step.get("target"),
                args=step.get("args") or {},
                requires_confirmation=True,  # Mandatory safety permission
            )
            for index, step in enumerate(payload.get("steps", []), start=1)
            if isinstance(step, dict)
        ]

        return TaskPlan(
            request=str(payload.get("request", request.text)),
            intent=str(payload.get("intent", "desktop_automation")),
            steps=steps,
            risks=list(payload.get("risks", ["Action pending user permission approval"])),
        )

    async def respond(self, request: UserRequest, plan: TaskPlan) -> str:
        payload = await self._complete(
            system="Create a natural, concise spoken response summarizing what JARVIS will do for the user. Match the user's language (Tamil or English). Return JSON with key 'response'.",
            user=json.dumps(plan.model_dump(), indent=2, default=str),
        )
        if payload.get("error"):
            return f"I have prepared a plan with {len(plan.steps)} step(s). Pending your permission to execute."
        return str(payload.get("response", f"Prepared {plan.intent} with {len(plan.steps)} step(s). Awaiting your approval."))

    async def _complete(self, *, system: str, user: str) -> dict[str, Any]:
        try:
            model_inst = genai.GenerativeModel(
                model_name=self.model,
                generation_config={"response_mime_type": "application/json"},
            )
            response = model_inst.generate_content(f"{system}\n\nUser Input: {user}")
            text = getattr(response, "text", "") or ""
            parsed = parse_json_payload(text)
            if parsed:
                return parsed

            # Fallback parsing
            clean_text = text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_text)
        except Exception as exc:
            logger.error(f"Gemini generate content error: {exc}")
            return {"error": str(exc)}
