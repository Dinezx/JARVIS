from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from jarvis.security.permissions import PermissionEvaluation, RiskLevel


@dataclass(slots=True)
class ConfirmationManager:
    auto_approve_normal: bool = True

    def request_confirmation(self, evaluation: PermissionEvaluation, args: dict[str, Any]) -> str:
        """Formats a human-readable confirmation prompt."""
        formatted_args = ", ".join(f"{k}='{v}'" for k, v in args.items()) if args else "none"
        
        prompt = (
            f"🛡️ PERMISSION REQUIRED [{evaluation.risk_level.value}]\n"
            f"Action: {evaluation.action}\n"
            f"Parameters: {formatted_args}\n"
            f"Reason: {evaluation.reason}\n"
            f"Do you approve executing this action? (yes/no)"
        )
        return prompt
