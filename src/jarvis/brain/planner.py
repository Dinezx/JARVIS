from __future__ import annotations

import uuid
import logging
from dataclasses import dataclass, field
from typing import Any
from jarvis.models.schemas import TaskPlan, TaskStep

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class TaskExecutionState:
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_request: str = ""
    current_step_index: int = 0
    completed_steps: list[dict[str, Any]] = field(default_factory=list)
    failed_steps: list[dict[str, Any]] = field(default_factory=list)
    verification_results: list[dict[str, Any]] = field(default_factory=list)
    max_retries_per_step: int = 3
    final_result: dict[str, Any] | None = None


class DynamicTaskPlanner:

    def create_plan_state(self, user_request: str, plan: TaskPlan) -> TaskExecutionState:
        return TaskExecutionState(
            user_request=user_request,
            current_step_index=0,
            completed_steps=[],
            failed_steps=[],
            verification_results=[],
        )

    def recover_failed_step(self, step: TaskStep, failure_reason: str, retry_count: int) -> TaskStep | None:
        """Determines fallback action when a primary desktop step fails (UI automation -> Keyboard shortcut -> OCR)."""
        if retry_count >= 3:
            logger.error(f"Step '{step.action}' exceeded maximum retries (3). Abandoning step.")
            return None

        action = step.action.lower()
        
        # Fallback Strategy 1: Search contact failed -> Try keyboard hotkey Ctrl+F
        if action in ["whatsapp_search_contact", "whatsapp_open_chat"]:
            return TaskStep(
                id=f"{step.id}-retry-{retry_count}",
                action="press_key",
                args={"key": "ctrl+f"},
                requires_confirmation=False,
            )

        # Fallback Strategy 2: App launch failed -> Try shell start command
        if action in ["launch_app", "open_application"]:
            return TaskStep(
                id=f"{step.id}-retry-{retry_count}",
                action="run_command",
                args={"command": f"start {step.args.get('application', '')}"},
                requires_confirmation=False,
            )

        return None
