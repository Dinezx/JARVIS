from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

# Mapping of friendly application names to execution configs
APP_REGISTRY: dict[str, dict[str, str]] = {
    "whatsapp": {
        "exe": "WhatsApp.exe",
        "shell_cmd": "start whatsapp:",
        "uri": "whatsapp:",
    },
    "chrome": {
        "exe": "chrome.exe",
        "path": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "path_x86": r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    },
    "notepad": {
        "exe": "notepad.exe",
    },
    "calculator": {
        "exe": "calc.exe",
        "uri": "calculator:",
    },
    "file explorer": {
        "exe": "explorer.exe",
    },
    "explorer": {
        "exe": "explorer.exe",
    },
    "settings": {
        "uri": "ms-settings:",
    },
    "edge": {
        "exe": "msedge.exe",
        "path": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    },
    "word": {
        "exe": "WINWORD.EXE",
    },
    "excel": {
        "exe": "EXCEL.EXE",
    },
    "paint": {
        "exe": "mspaint.exe",
    },
    "cmd": {
        "exe": "cmd.exe",
    },
    "powershell": {
        "exe": "powershell.exe",
    },
    "vscode": {
        "exe": "code",
    },
    "vs code": {
        "exe": "code",
    },
}


def find_and_launch_app(name: str) -> bool:
    """Attempts to find and launch an application by friendly name on Windows."""
    key = name.strip().lower()
    config = APP_REGISTRY.get(key)

    if config:
        # 1. Try URI handler (e.g. ms-settings:, whatsapp:)
        if "uri" in config:
            try:
                os.system(f"start {config['uri']}")
                return True
            except Exception:
                pass

        # 2. Try explicit path if defined
        for path_key in ("path", "path_x86"):
            if path_key in config and Path(config[path_key]).exists():
                try:
                    subprocess.Popen([config[path_key]])
                    return True
                except Exception:
                    pass

        # 3. Try shutil.which for PATH executables
        if "exe" in config:
            exe_path = shutil.which(config["exe"])
            if exe_path:
                try:
                    subprocess.Popen([exe_path])
                    return True
                except Exception:
                    pass
            # Try running executable directly via subprocess shell
            try:
                subprocess.Popen([config["exe"]], shell=True)
                return True
            except Exception:
                pass

    # Generic fallback: try launching via Windows start command
    try:
        subprocess.Popen(f'start "" "{name}"', shell=True)
        return True
    except Exception:
        return False
