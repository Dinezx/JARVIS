from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SafetyDecision:
    allowed: bool
    requires_confirmation: bool
    reason: str = ""


class SafetyGate:
    # All system-altering actions require user approval
    CONFIRMATION_REQUIRED_ACTIONS = {
        "open_application",
        "send_whatsapp_message",
        "type_text",
        "press_key",
        "run_command",
        "delete_file",
        "click_at",
        "focus_window",
    }

    HIGH_RISK_KEYWORDS = {"delete", "format", "shutdown", "registry", "admin", "password", "rmdir", "remove"}

    def evaluate(self, action: str, args: dict | None = None) -> SafetyDecision:
        lowered = action.lower()
        args_str = str(args or {}).lower()

        # Check for high risk actions
        is_high_risk = any(kw in lowered or kw in args_str for kw in self.HIGH_RISK_KEYWORDS)
        requires_confirm = lowered in self.CONFIRMATION_REQUIRED_ACTIONS or is_high_risk

        reason = "High risk security operation requiring user permission" if is_high_risk else "Action requires user permission"

        return SafetyDecision(
            allowed=True,
            requires_confirmation=requires_confirm,
            reason=reason if requires_confirm else "Safe read-only operation",
        )
