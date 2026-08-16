from __future__ import annotations

import os
import shutil
import glob
import zipfile
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class FileSystemService:

    def file_search(self, pattern: str, search_dir: str | None = None) -> dict[str, Any]:
        """Searches for files matching pattern in search_dir or Downloads/Documents."""
        base_dir = search_dir or os.path.expanduser("~/Downloads")
        results = []
        try:
            for root, _, files in os.walk(base_dir):
                for f in files:
                    if pattern.lower() in f.lower():
                        results.append(os.path.join(root, f))
                if len(results) >= 20:
                    break
            return {"success": True, "pattern": pattern, "files": results}
        except Exception as e:
            return {"success": False, "message": str(e), "files": []}

    def file_read(self, path: str, max_chars: int = 4000) -> dict[str, Any]:
        if not os.path.exists(path):
            return {"success": False, "message": f"File not found: {path}"}
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(max_chars)
            return {"success": True, "path": path, "content": content}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_create(self, path: str, content: str = "") -> dict[str, Any]:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "message": f"Created file {path}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_copy(self, src: str, dst: str) -> dict[str, Any]:
        try:
            shutil.copy2(src, dst)
            return {"success": True, "message": f"Copied {src} to {dst}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_move(self, src: str, dst: str) -> dict[str, Any]:
        try:
            shutil.move(src, dst)
            return {"success": True, "message": f"Moved {src} to {dst}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_rename(self, src: str, new_name: str) -> dict[str, Any]:
        try:
            dst = os.path.join(os.path.dirname(src), new_name)
            os.rename(src, dst)
            return {"success": True, "path": dst}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_delete(self, path: str) -> dict[str, Any]:
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            return {"success": True, "message": f"Deleted {path}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_open(self, path: str) -> dict[str, Any]:
        try:
            os.startfile(path)
            return {"success": True, "message": f"Opened file {path}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def file_info(self, path: str) -> dict[str, Any]:
        if not os.path.exists(path):
            return {"success": False, "message": f"File not found: {path}"}
        stat = os.stat(path)
        return {
            "success": True,
            "path": path,
            "size_bytes": stat.st_size,
            "created_at": stat.st_ctime,
            "modified_at": stat.st_mtime,
            "is_file": os.path.isfile(path),
            "is_dir": os.path.isdir(path),
        }

    def directory_list(self, path: str | None = None) -> dict[str, Any]:
        target = path or os.getcwd()
        try:
            items = os.listdir(target)
            return {"success": True, "path": target, "items": items}
        except Exception as e:
            return {"success": False, "message": str(e), "items": []}

    def zip_files(self, source_paths: list[str], output_zip: str) -> dict[str, Any]:
        try:
            with zipfile.ZipFile(output_zip, "w") as zf:
                for p in source_paths:
                    if os.path.exists(p):
                        zf.write(p, os.path.basename(p))
            return {"success": True, "zip_path": output_zip}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def unzip_files(self, zip_path: str, extract_to: str) -> dict[str, Any]:
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_to)
            return {"success": True, "extract_to": extract_to}
        except Exception as e:
            return {"success": False, "message": str(e)}
