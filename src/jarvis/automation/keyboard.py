from __future__ import annotations

import time
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    import pyperclip
except ImportError:
    pyperclip = None


@dataclass(slots=True)
class KeyboardAutomation:

    def keyboard_type(self, text: str) -> dict[str, Any]:
        """Types text into focused window using pyautogui or clipboard fallback for Tamil & Unicode."""
        if not text:
            return {"success": True, "message": "Empty text"}

        try:
            if pyperclip is not None and pyautogui is not None:
                pyperclip.copy(text)
                time.sleep(0.1)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.1)
                return {"success": True, "message": f"Typed text via clipboard ({len(text)} chars)"}
            elif pyautogui:
                pyautogui.write(text, interval=0.01)
                return {"success": True, "message": f"Typed text ({len(text)} chars)"}
            else:
                return {"success": False, "message": "Keyboard modules not available"}
        except Exception as e:
            return {"success": False, "message": f"Keyboard typing failed: {e}"}

    def keyboard_press(self, key: str) -> dict[str, Any]:
        """Presses a single key (e.g. 'enter', 'tab', 'esc', 'space')."""
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}

        try:
            pyautogui.press(key)
            return {"success": True, "key": key}
        except Exception as e:
            return {"success": False, "message": f"Failed to press key {key}: {e}"}

    def keyboard_hotkey(self, *keys: str) -> dict[str, Any]:
        """Presses a key combination (e.g. 'ctrl', 'c' or 'alt', 'tab')."""
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}

        try:
            pyautogui.hotkey(*keys)
            return {"success": True, "keys": keys}
        except Exception as e:
            return {"success": False, "message": f"Failed hotkey {keys}: {e}"}

    def keyboard_write_multiline(self, text: str) -> dict[str, Any]:
        """Writes multiline text line-by-line or via clipboard."""
        return self.keyboard_type(text)
