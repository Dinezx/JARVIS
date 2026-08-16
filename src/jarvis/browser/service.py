from __future__ import annotations

import webbrowser
from dataclasses import dataclass


@dataclass(slots=True)
class BrowserService:
    def open_url(self, url: str) -> dict:
        try:
            opened = webbrowser.open(url)
        except Exception as exc:
            return {"success": False, "message": f"failed to open url: {exc}"}
        if not opened:
            return {"success": False, "message": f"browser refused url: {url}"}
        return {"success": True, "message": f"opened url: {url}"}

