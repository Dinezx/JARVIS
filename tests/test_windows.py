from __future__ import annotations

import pytest
from jarvis.automation.windows import WindowsAutomation
from jarvis.automation.keyboard import KeyboardAutomation
from jarvis.automation.process_manager import ProcessManager


def test_windows_automation_list():
    win = WindowsAutomation()
    res = win.list_windows()
    assert "success" in res
    assert isinstance(res.get("windows", []), list)


def test_process_manager_telemetry():
    pm = ProcessManager()
    sys_info = pm.system_info()
    assert sys_info["success"] is True
    assert "cpu_count" in sys_info["info"]


def test_keyboard_type():
    kb = KeyboardAutomation()
    res = kb.keyboard_type("")
    assert res["success"] is True
