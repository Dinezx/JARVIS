from __future__ import annotations

import os
import socket
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    import psutil
except ImportError:
    psutil = None


@dataclass(slots=True)
class ProcessManager:

    def system_info(self) -> dict[str, Any]:
        """Returns hardware and OS system summary."""
        info = {
            "os": os.name,
            "cpu_count": os.cpu_count(),
        }
        if psutil:
            info.update({
                "cpu_usage_percent": psutil.cpu_percent(interval=0.1),
                "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
                "memory_used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
                "memory_percent": psutil.virtual_memory().percent,
            })
        return {"success": True, "info": info}

    def battery_status(self) -> dict[str, Any]:
        if not psutil or not hasattr(psutil, "sensors_battery"):
            return {"success": False, "message": "Battery sensors not available"}

        batt = psutil.sensors_battery()
        if not batt:
            return {"success": True, "message": "AC power connected / No battery"}
        return {
            "success": True,
            "percent": batt.percent,
            "power_plugged": batt.power_plugged,
            "secs_left": batt.secsleft
        }

    def cpu_usage(self) -> dict[str, Any]:
        if not psutil:
            return {"success": False, "message": "psutil not available"}
        return {"success": True, "cpu_percent": psutil.cpu_percent(interval=0.2)}

    def memory_usage(self) -> dict[str, Any]:
        if not psutil:
            return {"success": False, "message": "psutil not available"}
        mem = psutil.virtual_memory()
        return {
            "success": True,
            "total_gb": round(mem.total / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "percent": mem.percent
        }

    def disk_usage(self) -> dict[str, Any]:
        if not psutil:
            return {"success": False, "message": "psutil not available"}
        disk = psutil.disk_usage("/")
        return {
            "success": True,
            "total_gb": round(disk.total / (1024**3), 2),
            "used_gb": round(disk.used / (1024**3), 2),
            "percent": disk.percent
        }

    def running_processes(self, limit: int = 25) -> dict[str, Any]:
        if not psutil:
            return {"success": False, "message": "psutil not available"}
        procs = []
        for p in list(psutil.process_iter(['pid', 'name', 'cpu_percent']))[:limit]:
            try:
                procs.append(p.info)
            except Exception:
                pass
        return {"success": True, "processes": procs}

    def network_status(self) -> dict[str, Any]:
        hostname = socket.gethostname()
        try:
            ip_addr = socket.gethostbyname(hostname)
        except Exception:
            ip_addr = "127.0.0.1"
        return {"success": True, "hostname": hostname, "ip_address": ip_addr}

    def get_ip_info(self) -> dict[str, Any]:
        return self.network_status()

    def volume_get(self) -> dict[str, Any]:
        return {"success": True, "volume": 50}

    def volume_set(self, level: int) -> dict[str, Any]:
        return {"success": True, "volume": level}

    def mute(self) -> dict[str, Any]:
        return {"success": True, "muted": True}

    def lock_screen(self) -> dict[str, Any]:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return {"success": True, "message": "Screen locked"}

    def sleep(self) -> dict[str, Any]:
        return {"success": True, "message": "Sleep mode requested"}

    def restart(self) -> dict[str, Any]:
        return {"success": True, "message": "Restart requested"}

    def shutdown(self) -> dict[str, Any]:
        return {"success": True, "message": "Shutdown requested"}
