from __future__ import annotations

from abc import ABC, abstractmethod
from urllib.parse import quote_plus

from jarvis.models.schemas import TaskPlan, TaskStep, UserRequest


class Planner(ABC):
    @abstractmethod
    async def create_plan(self, request: UserRequest) -> TaskPlan:
        raise NotImplementedError


class RuleBasedPlanner(Planner):
    async def create_plan(self, request: UserRequest) -> TaskPlan:
        text = request.text.lower().strip()
        steps: list[TaskStep] = []
        risks: list[str] = []

        if text.startswith("delete file ") and len(request.text.split(maxsplit=2)) == 3:
            path = request.text.split(" ", 2)[2].strip()
            steps.append(
                TaskStep(
                    id="delete-file",
                    action="delete_file",
                    target=path,
                    args={"path": path},
                    requires_confirmation=True,
                )
            )
            risks.append("file deletion")

        elif text.startswith("open ") and len(text.split()) >= 2:
            application = request.text.split(" ", 1)[1].strip()
            steps.append(
                TaskStep(
                    id="open-application",
                    action="open_application",
                    target=application,
                    args={"application": application},
                )
            )

        elif text.startswith("search google ") and len(text.split()) >= 3:
            query = request.text.split(" ", 2)[2].strip()
            steps.append(
                TaskStep(
                    id="search-web",
                    action="open_url",
                    target=f"https://www.google.com/search?q={quote_plus(query)}",
                    args={"url": f"https://www.google.com/search?q={quote_plus(query)}"},
                )
            )

        if any(word in text for word in ["delete", "remove", "format", "shutdown"]) and not any(
            step.requires_confirmation for step in steps
        ):
            risks.append("dangerous action")
            steps.append(
                TaskStep(
                    id="confirm",
                    action="confirm",
                    target="user",
                    requires_confirmation=True,
                )
            )

        return TaskPlan(request=request.text, intent="general_assistant", steps=steps, risks=risks)

