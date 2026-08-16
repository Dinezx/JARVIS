from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from jarvis.memory.stores import MemoryStore


@dataclass(slots=True)
class MemoryService(MemoryStore):
    sqlite_path: Path
    chroma_path: Path
    enabled: bool = True
    _connection: sqlite3.Connection | None = None

    @classmethod
    def from_settings(cls, settings: object) -> "MemoryService":
        memory = getattr(settings, "memory")
        return cls(
            sqlite_path=Path(memory.sqlite_path),
            chroma_path=Path(memory.chroma_path),
            enabled=bool(memory.enabled),
        )

    async def initialize(self) -> None:
        if not self.enabled:
            return
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        self.chroma_path.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.sqlite_path)
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self._connection.commit()

    async def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None
