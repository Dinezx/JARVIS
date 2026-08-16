from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    import pyautogui
except ImportError:
    pyautogui = None


@dataclass(slots=True)
class MouseAutomation:

    def mouse_move(self, x: int, y: int) -> dict[str, Any]:
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}
        try:
            pyautogui.moveTo(x, y)
            return {"success": True, "x": x, "y": y}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def mouse_click(self, x: int | None = None, y: int | None = None) -> dict[str, Any]:
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y)
            else:
                pyautogui.click()
            return {"success": True, "clicked_at": {"x": x, "y": y}}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def mouse_double_click(self, x: int | None = None, y: int | None = None) -> dict[str, Any]:
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}
        try:
            if x is not None and y is not None:
                pyautogui.doubleClick(x, y)
            else:
                pyautogui.doubleClick()
            return {"success": True}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def mouse_right_click(self, x: int | None = None, y: int | None = None) -> dict[str, Any]:
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}
        try:
            if x is not None and y is not None:
                pyautogui.rightClick(x, y)
            else:
                pyautogui.rightClick()
            return {"success": True}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def mouse_scroll(self, amount: int) -> dict[str, Any]:
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}
        try:
            pyautogui.scroll(amount)
            return {"success": True, "amount": amount}
        except Exception as e:
            return {"success": False, "message": str(e)}
