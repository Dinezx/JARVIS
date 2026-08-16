from __future__ import annotations

import time
import logging
from dataclasses import dataclass
from typing import Any

from jarvis.desktop.controller import DesktopController

logger = logging.getLogger(__name__)

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    import pyperclip
except ImportError:
    pyperclip = None


@dataclass(slots=True)
class WhatsAppService:
    desktop: DesktopController

    def open_whatsapp(self) -> dict[str, Any]:
        """Opens or brings WhatsApp Desktop to the foreground."""
        focus_res = self.desktop.focus_window("WhatsApp")
        if focus_res["success"]:
            return focus_res

        launch_res = self.desktop.open_application("whatsapp")
        time.sleep(2.5)  # Wait for app window to open
        self.desktop.focus_window("WhatsApp")
        return launch_res

    def send_message(self, contact: str, message: str) -> dict[str, Any]:
        """Searches for a contact on WhatsApp Desktop and sends a message (supports Tamil & English)."""
        open_res = self.open_whatsapp()
        if not open_res["success"]:
            return {"success": False, "message": f"Could not open WhatsApp: {open_res.get('message')}"}

        time.sleep(1.0)

        # 1. Search for contact using Ctrl + F or Ctrl + N
        if pyautogui:
            pyautogui.hotkey("ctrl", "f")
            time.sleep(0.5)
            # Clear search bar with Ctrl + A + Backspace
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            time.sleep(0.3)

        # 2. Type contact name & open chat
        type_contact_res = self.desktop.type_text(contact, press_enter=False)
        if not type_contact_res["success"]:
            return type_contact_res

        time.sleep(1.0)
        if pyautogui:
            pyautogui.press("down")
            time.sleep(0.3)
            pyautogui.press("enter")
            time.sleep(0.8)

        # 3. Type message & send
        type_msg_res = self.desktop.type_text(message, press_enter=True)
        if not type_msg_res["success"]:
            return type_msg_res

        return {"success": True, "message": f"Successfully sent WhatsApp message to '{contact}': {message}"}

    def read_new_messages(self) -> dict[str, Any]:
        """Reads recent messages / unread conversations from WhatsApp Desktop using screen capture and text extraction."""
        open_res = self.open_whatsapp()
        if not open_res["success"]:
            return {"success": False, "message": "WhatsApp Desktop is not running"}

        time.sleep(1.0)

        # Select first chat or unread filter if available
        if pyautogui and pyperclip:
            # Copy active chat history by selecting all text in current chat pane if available
            # Or tab into message list and copy text
            pyautogui.hotkey("ctrl", "f")
            time.sleep(0.3)
            pyautogui.press("esc")
            time.sleep(0.3)

            # Copy chat messages using clipboard
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.3)

            clipboard_text = pyperclip.paste()
            if clipboard_text and len(clipboard_text.strip()) > 0:
                lines = [line.strip() for line in clipboard_text.splitlines() if line.strip()]
                recent_lines = lines[-15:]  # Get last 15 lines
                return {
                    "success": True,
                    "message": "Extracted recent WhatsApp messages",
                    "messages": recent_lines,
                    "raw": "\n".join(recent_lines),
                }

        # Fallback: Capture screenshot of WhatsApp window for visual analysis
        ss_res = self.desktop.capture_screenshot()
        return {
            "success": True,
            "message": "Captured WhatsApp screen for message verification.",
            "screenshot_path": ss_res.get("path"),
            "messages": ["Captured active WhatsApp screen. Use vision analysis to inspect."],
        }

    def read_chat(self, contact: str) -> dict[str, Any]:
        """Opens chat with specific contact and reads recent messages."""
        open_res = self.open_whatsapp()
        if not open_res["success"]:
            return open_res

        time.sleep(0.5)
        if pyautogui:
            pyautogui.hotkey("ctrl", "f")
            time.sleep(0.4)
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")

        self.desktop.type_text(contact, press_enter=False)
        time.sleep(0.8)
        if pyautogui:
            pyautogui.press("down")
            time.sleep(0.3)
            pyautogui.press("enter")
            time.sleep(0.8)

        return self.read_new_messages()
