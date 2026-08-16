from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class FileSystemService:
    def delete_file(self, path: str) -> dict:
        target = Path(path)
        try:
            if not target.exists():
                return {"success": False, "message": f"file not found: {path}"}
            if target.is_dir():
                return {"success": False, "message": f"refusing to delete directory: {path}"}
            target.unlink()
        except Exception as exc:
            return {"success": False, "message": f"failed to delete file: {exc}"}
        return {"success": True, "message": f"deleted file: {path}"}
