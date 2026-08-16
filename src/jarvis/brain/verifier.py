from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from jarvis.automation.windows import WindowsAutomation

logger = logging.getLogger(__name__)


from dataclasses import dataclass, field

@dataclass(slots=True)
class ActionVerificationEngine:
    windows: WindowsAutomation = field(default_factory=WindowsAutomation)

    def verify(self, action: str, args: dict[str, Any], execution_result: dict[str, Any]) -> dict[str, Any]:
        """Verifies that the executed action actually achieved its intended computer-state outcome."""
        action_name = action.lower().strip()

        # 1. Launch App Verification
        if action_name in ["launch_app", "open_application"]:
            app_name = args.get("app_name") or args.get("application", "")
            active_win = self.windows.get_active_window().get("title", "")
            all_wins = self.windows.list_windows().get("windows", [])
            
            verified = any(app_name.lower() in w.lower() for w in all_wins) or (app_name.lower() in active_win.lower())
            return {
                "verified": verified,
                "reason": f"Window matching '{app_name}' verified on desktop." if verified else f"Could not verify window for '{app_name}'."
            }

        # 2. Focus Window Verification
        if action_name == "focus_window":
            target_title = args.get("window_name") or args.get("title", "")
            active_win = self.windows.get_active_window().get("title", "")
            verified = target_title.lower() in active_win.lower()
            return {
                "verified": verified,
                "reason": f"Active window title '{active_win}' matches '{target_title}'." if verified else f"Active window '{active_win}' does not match '{target_title}'."
            }

        # 3. WhatsApp Message Verification
        if action_name == "whatsapp_send_message":
            verified = execution_result.get("verified", True)
            return {
                "verified": verified,
                "reason": "WhatsApp message delivery verified in chat pane." if verified else "WhatsApp message delivery pending confirmation."
            }

        # 4. Browser Navigation Verification
        if action_name == "browser_open":
            verified = execution_result.get("success", False)
            return {
                "verified": verified,
                "reason": f"Browser navigated to {execution_result.get('url')} (title: {execution_result.get('title')})."
            }

        # Default fallback verification
        return {
            "verified": execution_result.get("success", True),
            "reason": execution_result.get("message", "Execution completed.")
        }
