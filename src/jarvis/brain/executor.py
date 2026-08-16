from __future__ import annotations

from dataclasses import dataclass

from jarvis.models.schemas import ExecutionResult, TaskPlan
from jarvis.tools.router import ToolRouter


@dataclass(slots=True)
class TaskExecutor:
    tools: ToolRouter
    confirm_dangerous_actions: bool = True

    async def execute(self, plan: TaskPlan, *, confirmed: bool = False) -> ExecutionResult:
        if any(step.requires_confirmation for step in plan.steps) and self.confirm_dangerous_actions and not confirmed:
            return ExecutionResult(
                success=False,
                message="execution paused pending confirmation",
                data={"plan": plan.model_dump(), "confirmation_required": True},
            )

        results: list[dict] = []
        for step in plan.steps:
            safety = self.tools.evaluate(step.action)
            if step.requires_confirmation and safety.requires_confirmation and not confirmed:
                return ExecutionResult(
                    success=False,
                    message="execution paused pending confirmation",
                    data={"plan": plan.model_dump(), "blocked_step": step.model_dump(), "confirmation_required": True},
                )
            if not safety.allowed:
                return ExecutionResult(
                    success=False,
                    message=f"blocked by safety gate: {safety.reason}",
                    data={"plan": plan.model_dump(), "blocked_step": step.model_dump()},
                )

            result = await self.tools.execute(step.action, step.args)
            results.append({"step": step.model_dump(), "result": result})
            if not result.get("success", False):
                return ExecutionResult(
                    success=False,
                    message=f"step failed: {step.action}",
                    data={"plan": plan.model_dump(), "results": results},
                )

        return ExecutionResult(
            success=True,
            message="plan executed successfully",
            data={"plan": plan.model_dump(), "results": results},
        )

