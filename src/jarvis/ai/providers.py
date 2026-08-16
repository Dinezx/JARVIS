from __future__ import annotations

from abc import ABC, abstractmethod

from jarvis.models.schemas import TaskPlan, UserRequest


class AIProvider(ABC):
    @abstractmethod
    async def understand(self, request: UserRequest) -> str:
        raise NotImplementedError

    @abstractmethod
    async def plan(self, request: UserRequest) -> TaskPlan:
        raise NotImplementedError

    @abstractmethod
    async def respond(self, request: UserRequest, plan: TaskPlan) -> str:
        raise NotImplementedError
