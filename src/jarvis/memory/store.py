from __future__ import annotations

import os
import sqlite3
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

try:
    import chromadb
except ImportError:
    chromadb = None


@dataclass(slots=True)
class MemoryStore:
    sqlite_path: str = field(default_factory=lambda: os.path.join(os.getcwd(), "data", "jarvis_memory.db"))
    chroma_dir: str = field(default_factory=lambda: os.path.join(os.getcwd(), "data", "chroma_db"))
    _chroma_client: any = field(default=None, init=False)
    _collection: any = field(default=None, init=False)

    def __post_init__(self):
        os.makedirs(os.path.dirname(self.sqlite_path), exist_ok=True)
        self._init_sqlite()
        if chromadb:
            try:
                os.makedirs(self.chroma_dir, exist_ok=True)
                self._chroma_client = chromadb.PersistentClient(path=self.chroma_dir)
                self._collection = self._chroma_client.get_or_create_collection(name="jarvis_memory")
            except Exception as e:
                logger.warning(f"ChromaDB initialization failed: {e}")

    def _init_sqlite(self):
        try:
            conn = sqlite3.connect(self.sqlite_path)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    category TEXT DEFAULT 'general',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"SQLite init error: {e}")

    def memory_save(self, content: str, category: str = "user_preference") -> dict[str, Any]:
        """Saves a permanent memory item into SQLite and ChromaDB."""
        if not content.strip():
            return {"success": False, "message": "Empty memory content"}

        try:
            conn = sqlite3.connect(self.sqlite_path)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO memories (content, category) VALUES (?, ?)", (content, category))
            mem_id = cursor.lastrowid
            conn.commit()
            conn.close()

            if self._collection:
                self._collection.add(
                    documents=[content],
                    metadatas=[{"category": category}],
                    ids=[f"mem-{mem_id}"]
                )

            return {"success": True, "id": mem_id, "message": f"Saved memory: '{content}'"}
        except Exception as e:
            return {"success": False, "message": f"Failed to save memory: {e}"}

    def memory_recall(self, query: str, limit: int = 5) -> dict[str, Any]:
        """Recalls relevant memories using semantic vector search or keyword query."""
        results = []

        if self._collection:
            try:
                res = self._collection.query(query_texts=[query], n_results=limit)
                docs = res.get("documents", [[]])[0]
                results.extend(docs)
            except Exception as e:
                logger.warning(f"ChromaDB query error: {e}")

        # Fallback to SQLite query
        if not results:
            try:
                conn = sqlite3.connect(self.sqlite_path)
                cursor = conn.cursor()
                cursor.execute("SELECT content FROM memories WHERE content LIKE ? LIMIT ?", (f"%{query}%", limit))
                rows = cursor.fetchall()
                results.extend([r[0] for r in rows])
                conn.close()
            except Exception as e:
                logger.error(f"SQLite query error: {e}")

        return {"success": True, "query": query, "memories": results}
