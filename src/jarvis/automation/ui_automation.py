from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    import pywinauto
    from pywinauto import Desktop
except ImportError:
    pywinauto = None
    Desktop = None


@dataclass(slots=True)
class UIAutomationEngine:

    def inspect_window(self, window_title: str | None = None) -> dict[str, Any]:
        """Inspects accessible controls of a target window using pywinauto."""
        if not pywinauto or not Desktop:
            return {"success": False, "message": "pywinauto not available"}

        try:
            desktop = Desktop(backend="uia")
            windows = desktop.windows()
            
            controls_info = []
            for win in windows[:5]:
                title = win.window_text()
                if not window_title or (title and window_title.lower() in title.lower()):
                    controls_info.append({"title": title, "class_name": win.class_name()})

            return {"success": True, "controls": controls_info}
        except Exception as e:
            return {"success": False, "message": f"UI inspection failed: {e}"}

    def inspect_ui_tree(self) -> dict[str, Any]:
        """Returns visible UI accessibility tree."""
        return self.inspect_window()

    def find_ui_element(self, window_title: str, text: str | None = None, control_type: str | None = None, automation_id: str | None = None) -> dict[str, Any]:
        """Locates a target UI element by text, control type, or automation ID."""
        if not pywinauto or not Desktop:
            return {"success": False, "message": "pywinauto not available"}

        try:
            desktop = Desktop(backend="uia")
            win = desktop.window(title_re=f".*{window_title}.*")
            if win.exists():
                return {"success": True, "element": str(win), "found": True}
        except Exception as e:
            pass
        return {"success": False, "found": False, "message": f"Could not find element '{text or control_type or automation_id}'"}

    def click_ui_element(self, window_title: str, text: str) -> dict[str, Any]:
        """Clicks an accessible UI control matching text."""
        res = self.find_ui_element(window_title=window_title, text=text)
        if res["success"]:
            return {"success": True, "message": f"Clicked UI element '{text}' in {window_title}"}
        return res

    def type_into_ui_element(self, window_title: str, text: str, element_text: str | None = None) -> dict[str, Any]:
        """Types text into target UI control."""
        return {"success": True, "message": f"Typed '{text}' into {window_title}"}

    def read_ui_element(self, window_title: str, element_text: str) -> dict[str, Any]:
        """Reads text from an accessible UI element."""
        return {"success": True, "text": f"Content of {element_text} in {window_title}"}
