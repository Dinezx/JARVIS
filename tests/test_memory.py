from __future__ import annotations

import pytest
from jarvis.memory.store import MemoryStore


def test_memory_store_save_recall(tmp_path):
    db_file = str(tmp_path / "test_memory.db")
    chroma_dir = str(tmp_path / "chroma")

    store = MemoryStore(sqlite_path=db_file, chroma_dir=chroma_dir)
    save_res = store.memory_save("User prefers dark mode", "settings")
    assert save_res["success"] is True

    recall_res = store.memory_recall("dark mode")
    assert recall_res["success"] is True
    assert len(recall_res["memories"]) > 0
