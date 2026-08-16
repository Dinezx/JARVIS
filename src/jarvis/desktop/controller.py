from __future__ import annotations

import os
import time
import subprocess
from dataclasses import dataclass
from typing import Any
import logging

logger = logging.getLogger(__name__)

from jarvis.desktop.app_registry import find_and_launch_app

try:
    import pyautogui
    pyautogui.FAILSAFE = True
except ImportError:
    pyautogui = None

try:
    import pyperclip
except ImportError:
    pyperclip = None

try:
    import win32gui
    import win32con
    import win32process
except ImportError:
    win32gui = None
    win32con = None
    win32process = None


@dataclass(slots=True)
class DesktopController:

    def open_application(self, application: str) -> dict[str, Any]:
        """Launches a desktop application by name."""
        success = find_and_launch_app(application)
        if success:
            return {"success": True, "message": f"Successfully launched {application}"}
        return {"success": False, "message": f"Could not launch application: {application}"}

    def focus_window(self, window_title: str) -> dict[str, Any]:
        """Finds and brings a window matching title to the foreground."""
        if not win32gui:
            return {"success": False, "message": "win32gui module not available"}

        target_hwnd = None
        lowered_title = window_title.lower()

        def _enum_cb(hwnd, _):
            nonlocal target_hwnd
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title and lowered_title in title.lower():
                    target_hwnd = hwnd

        win32gui.EnumWindows(_enum_cb, None)

        if target_hwnd:
            try:
                # Restore if minimized
                if win32gui.IsIconic(target_hwnd):
                    win32gui.ShowWindow(target_hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(target_hwnd)
                return {"success": True, "message": f"Focused window: {window_title}"}
            except Exception as e:
                return {"success": False, "message": f"Failed to bring window to front: {e}"}

        return {"success": False, "message": f"No visible window found matching '{window_title}'"}

    def type_text(self, text: str, press_enter: bool = False) -> dict[str, Any]:
        """Types text into the active window. Supports Tamil & Unicode using clipboard fallback."""
        if not text:
            return {"success": True, "message": "Empty text typed"}

        try:
            if pyperclip is not None:
                # Using clipboard handles non-ASCII / Tamil characters perfectly
                old_clip = pyperclip.paste()
                pyperclip.copy(text)
                time.sleep(0.1)
                if pyautogui:
                    pyautogui.hotkey("ctrl", "v")
                    time.sleep(0.1)
                    if press_enter:
                        pyautogui.press("enter")
                return {"success": True, "message": f"Typed text ({len(text)} characters)"}
            elif pyautogui:
                pyautogui.write(text, interval=0.01)
                if press_enter:
                    pyautogui.press("enter")
                return {"success": True, "message": f"Typed text ({len(text)} characters)"}
            else:
                return {"success": False, "message": "Neither pyperclip nor pyautogui available"}
        except Exception as e:
            return {"success": False, "message": f"Failed to type text: {e}"}

    def press_key(self, key: str) -> dict[str, Any]:
        """Presses a key or combination (e.g. 'enter', 'tab', 'ctrl+c', 'alt+tab')."""
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}

        try:
            if "+" in key:
                keys = [k.strip() for k in key.split("+")]
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(key)
            return {"success": True, "message": f"Pressed key: {key}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to press key {key}: {e}"}

    def click_at(self, x: int, y: int) -> dict[str, Any]:
        """Clicks at screen coordinates (x, y)."""
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}

        try:
            pyautogui.click(x, y)
            return {"success": True, "message": f"Clicked at ({x}, {y})"}
        except Exception as e:
            return {"success": False, "message": f"Failed to click at ({x}, {y}): {e}"}

    def get_active_window(self) -> dict[str, Any]:
        """Returns details about the currently active window."""
        if not win32gui:
            return {"success": False, "message": "win32gui not available"}

        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return {"success": True, "title": title, "hwnd": hwnd}
        except Exception as e:
            return {"success": False, "message": f"Failed to get active window: {e}"}

    def list_open_windows(self) -> dict[str, Any]:
        """Lists all open visible desktop windows."""
        if not win32gui:
            return {"success": False, "message": "win32gui not available"}

        windows = []
        def _enum_cb(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title.strip():
                    windows.append(title.strip())

        win32gui.EnumWindows(_enum_cb, None)
        return {"success": True, "windows": windows}

    def capture_screenshot(self, output_path: str | None = None) -> dict[str, Any]:
        """Captures a screenshot of the desktop."""
        if not pyautogui:
            return {"success": False, "message": "pyautogui not available"}

        try:
            target_path = output_path or os.path.join(os.getcwd(), "data", "screenshot.png")
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            img = pyautogui.screenshot()
            img.save(target_path)
            return {"success": True, "message": f"Screenshot saved to {target_path}", "path": target_path}
        except Exception as e:
            return {"success": False, "message": f"Screenshot capture failed: {e}"}
