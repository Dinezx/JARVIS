from __future__ import annotations

import re
from enum import Enum
from dataclasses import dataclass, field


class RiskLevel(str, Enum):
    READ_ONLY = "READ_ONLY"
    NORMAL_ACTION = "NORMAL_ACTION"
    EXTERNAL_SEND = "EXTERNAL_SEND"
    DESTRUCTIVE = "DESTRUCTIVE"
    SENSITIVE = "SENSITIVE"


@dataclass(slots=True)
class PermissionEvaluation:
    action: str
    risk_level: RiskLevel
    requires_confirmation: bool
    reason: str


class PermissionPolicy:

    READ_ONLY_ACTIONS = {
        "list_windows", "get_active_window", "screen_capture", "screen_ocr",
        "screen_find_text", "inspect_window", "inspect_ui_tree", "browser_read_page",
        "browser_current_page", "browser_screenshot", "file_info", "directory_list",
        "file_search", "system_info", "battery_status", "cpu_usage", "memory_usage",
        "disk_usage", "running_processes", "network_status", "get_ip_info",
        "volume_get", "clipboard_get", "memory_recall", "notes_read"
    }

    EXTERNAL_SEND_ACTIONS = {
        "whatsapp_send_message", "whatsapp_attach_file", "browser_upload",
        "email_send", "form_submit"
    }

    DESTRUCTIVE_ACTIONS = {
        "file_delete", "directory_delete", "shutdown", "restart",
        "registry_modify", "close_app"
    }

    HIGH_RISK_KEYWORDS = [
        "delete", "format", "shutdown", "restart", "rmdir", "remove", "overwrite"
    ]

    def evaluate(self, action: str, args: dict | None = None) -> PermissionEvaluation:
        action_name = action.lower().strip()
        args_str = str(args or {}).lower()

        # Check for sensitive data handling
        if any(sec in args_str for sec in ["password", "secret", "private_key", "token", "credit_card"]):
            return PermissionEvaluation(
                action=action,
                risk_level=RiskLevel.SENSITIVE,
                requires_confirmation=True,
                reason="Operation involves sensitive credentials or authentication secrets.",
            )

        if action_name in self.DESTRUCTIVE_ACTIONS or any(kw in action_name or kw in args_str for kw in self.HIGH_RISK_KEYWORDS):
            return PermissionEvaluation(
                action=action,
                risk_level=RiskLevel.DESTRUCTIVE,
                requires_confirmation=True,
                reason=f"Destructive action '{action}' requires explicit confirmation.",
            )

        if action_name in self.EXTERNAL_SEND_ACTIONS:
            return PermissionEvaluation(
                action=action,
                risk_level=RiskLevel.EXTERNAL_SEND,
                requires_confirmation=True,
                reason=f"External transmission action '{action}' requires user approval.",
            )

        if action_name in self.READ_ONLY_ACTIONS:
            return PermissionEvaluation(
                action=action,
                risk_level=RiskLevel.READ_ONLY,
                requires_confirmation=False,
                reason="Safe read-only operation.",
            )

        # Default fallback for interactive laptop control actions
        return PermissionEvaluation(
            action=action,
            risk_level=RiskLevel.NORMAL_ACTION,
            requires_confirmation=False,
            reason="Standard computer control operation.",
        )
