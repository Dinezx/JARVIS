from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class PluginContext:
    name: str
    version: str


class Plugin(ABC):
    name: str

    @abstractmethod
    def register(self, context: PluginContext) -> None:
        raise NotImplementedError
