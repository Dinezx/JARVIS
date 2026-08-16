from __future__ import annotations

import json
from typing import Any

from jarvis.models.schemas import TaskPlan, TaskStep


def parse_json_payload(content: str) -> dict[str, Any]:
    try:
        payload = json.loads(content)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass
    return {}


def build_task_plan(payload: dict[str, Any], fallback_request: str) -> TaskPlan:
    steps = [
        TaskStep(
            id=str(step.get("id", f"step-{index}")),
            action=str(step.get("action", "noop")),
            target=step.get("target"),
            args=step.get("args") or {},
            requires_confirmation=bool(step.get("requires_confirmation", False)),
        )
        for index, step in enumerate(payload.get("steps", []), start=1)
        if isinstance(step, dict)
    ]

    return TaskPlan(
        request=str(payload.get("request", fallback_request)),
        intent=str(payload.get("intent", "general_assistant")),
        steps=steps,
        risks=list(payload.get("risks", [])) if isinstance(payload.get("risks", []), list) else [],
    )
