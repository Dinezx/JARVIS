from __future__ import annotations

import asyncio
import os
import subprocess
from dataclasses import dataclass


@dataclass(slots=True)
class TerminalService:
    async def run(self, command: str) -> dict:
        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.getcwd(),
            )
            stdout, stderr = await process.communicate()
        except Exception as exc:
            return {"success": False, "message": f"failed to run command: {exc}"}

        return {
            "success": process.returncode == 0,
            "message": "command executed" if process.returncode == 0 else "command failed",
            "returncode": process.returncode,
            "stdout": stdout.decode(errors="replace") if stdout else "",
            "stderr": stderr.decode(errors="replace") if stderr else "",
        }

