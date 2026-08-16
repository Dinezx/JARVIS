from __future__ import annotations

import os
import shutil
import subprocess
import time
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    import win32gui
    import win32con
    import win32process
except ImportError:
    win32gui = None
    win32con = None
    win32process = None

try:
    import psutil
except ImportError:
    psutil = None

from jarvis.desktop.app_registry import find_and_launch_app


@dataclass(slots=True)
class WindowsAutomation:

    def launch_app(self, app_name: str) -> dict[str, Any]:
        """Launches an application and verifies process creation."""
        success = find_and_launch_app(app_name)
        time.sleep(1.5)  # Wait for app window / process creation
        
        active = self.get_active_window()
        is_running = any(app_name.lower() in w.lower() for w in self.list_windows().get("windows", []))
        
        return {
            "success": success or is_running,
            "app_name": app_name,
            "active_window": active.get("title", ""),
            "message": f"Successfully launched {app_name}" if (success or is_running) else f"Failed to launch {app_name}"
        }

    def close_app(self, app_name: str) -> dict[str, Any]:
        """Safely closes an application matching process/window name."""
        if not psutil:
            return {"success": False, "message": "psutil not installed"}

        closed_count = 0
        target = app_name.lower()

        for proc in psutil.process_iter(['pid', 'name']):
            try:
                pname = proc.info['name'].lower()
                if target in pname:
                    proc.terminate()
                    closed_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        return {
            "success": closed_count > 0,
            "closed_count": closed_count,
            "message": f"Closed {closed_count} process(es) matching {app_name}"
        }

    def focus_window(self, window_name: str) -> dict[str, Any]:
        """Brings a window with matching title to foreground."""
        if not win32gui:
            return {"success": False, "message": "win32gui not available"}

        target_hwnd = None
        lowered = window_name.lower()

        def _enum_cb(hwnd, _):
            nonlocal target_hwnd
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title and lowered in title.lower():
                    target_hwnd = hwnd

        win32gui.EnumWindows(_enum_cb, None)

        if target_hwnd:
            try:
                if win32gui.IsIconic(target_hwnd):
                    win32gui.ShowWindow(target_hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(target_hwnd)
                return {"success": True, "title": window_name, "hwnd": target_hwnd}
            except Exception as e:
                return {"success": False, "message": f"Failed to set foreground window: {e}"}

        return {"success": False, "message": f"No window title matching '{window_name}'"}

    def list_windows(self) -> dict[str, Any]:
        """Lists all open visible desktop windows."""
        if not win32gui:
            return {"success": False, "windows": []}

        results = []
        def _enum_cb(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title.strip():
                    results.append(title.strip())

        win32gui.EnumWindows(_enum_cb, None)
        return {"success": True, "windows": results}

    def get_active_window(self) -> dict[str, Any]:
        """Returns details of currently active window."""
        if not win32gui:
            return {"success": False, "title": ""}

        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return {"success": True, "title": title, "hwnd": hwnd}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def maximize_window(self, window_name: str) -> dict[str, Any]:
        if not win32gui:
            return {"success": False, "message": "win32gui not available"}

        res = self.focus_window(window_name)
        if res["success"]:
            win32gui.ShowWindow(res["hwnd"], win32con.SW_MAXIMIZE)
            return {"success": True, "message": f"Maximized {window_name}"}
        return res

    def minimize_window(self, window_name: str) -> dict[str, Any]:
        if not win32gui:
            return {"success": False, "message": "win32gui not available"}

        res = self.focus_window(window_name)
        if res["success"]:
            win32gui.ShowWindow(res["hwnd"], win32con.SW_MINIMIZE)
            return {"success": True, "message": f"Minimized {window_name}"}
        return res
