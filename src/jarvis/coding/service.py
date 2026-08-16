from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CodingService:
    def generate_code(self, prompt: str) -> dict:
        return {"success": False, "message": f"coding workflow not implemented: {prompt}"}
