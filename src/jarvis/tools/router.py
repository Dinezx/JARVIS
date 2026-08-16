from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

from jarvis.tools.safety import SafetyGate, SafetyDecision


ToolHandler = Callable[[dict], Awaitable[dict] | dict]


@dataclass(slots=True)
class ToolRouter:
    safety_gate: SafetyGate = field(default_factory=SafetyGate)
    handlers: dict[str, ToolHandler] = field(default_factory=dict)

    def register(self, name: str, handler: ToolHandler) -> None:
        self.handlers[name] = handler

    def evaluate(self, action: str) -> SafetyDecision:
        return self.safety_gate.evaluate(action)

    async def execute(self, name: str, payload: dict) -> dict:
        handler = self.handlers.get(name)
        if handler is None:
            return {"success": False, "error": f"unknown tool: {name}"}
        result = handler(payload)
        if inspect.isawaitable(result):
            return await result  # type: ignore[return-value]
        return result

