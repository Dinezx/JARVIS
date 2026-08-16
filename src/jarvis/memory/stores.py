from __future__ import annotations

from abc import ABC, abstractmethod


class MemoryStore(ABC):
    @abstractmethod
    async def initialize(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def close(self) -> None:
        raise NotImplementedError
