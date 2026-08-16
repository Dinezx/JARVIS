from __future__ import annotations

from typing import Any

# Comprehensive declarations for Gemini & OpenAI function calling
TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "launch_app",
        "description": "Launches a Windows application by friendly name (e.g. 'whatsapp', 'chrome', 'notepad', 'calculator', 'file explorer', 'vscode', 'word', 'excel').",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Application name to open"}
            },
            "required": ["app_name"],
        },
    },
    {
        "name": "close_app",
        "description": "Safely closes a running application by process/window name.",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {"type": "string", "description": "Process or window name to close"}
            },
            "required": ["app_name"],
        },
    },
    {
        "name": "focus_window",
        "description": "Brings a desktop window matching name to foreground.",
        "parameters": {
            "type": "object",
            "properties": {
                "window_name": {"type": "string", "description": "Window title to focus"}
            },
            "required": ["window_name"],
        },
    },
    {
        "name": "list_windows",
        "description": "Lists all visible open desktop windows.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_active_window",
        "description": "Gets details of currently active window.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "keyboard_type",
        "description": "Types text into active window. Supports Tamil & English via clipboard.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to type"}
            },
            "required": ["text"],
        },
    },
    {
        "name": "keyboard_press",
        "description": "Presses a single key (e.g. 'enter', 'tab', 'esc', 'space').",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Key name"}
            },
            "required": ["key"],
        },
    },
    {
        "name": "keyboard_hotkey",
        "description": "Presses a hotkey combination (e.g. ['ctrl', 'c'], ['alt', 'tab']).",
        "parameters": {
            "type": "object",
            "properties": {
                "keys": {"type": "array", "items": {"type": "string"}, "description": "Keys in shortcut"}
            },
            "required": ["keys"],
        },
    },
    {
        "name": "mouse_click",
        "description": "Clicks at screen coordinates (x, y) or current position.",
        "parameters": {
            "type": "object",
            "properties": {
                "x": {"type": "integer"},
                "y": {"type": "integer"}
            },
        },
    },
    {
        "name": "screen_capture",
        "description": "Captures a screenshot of the computer screen.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "screen_ocr",
        "description": "Extracts text from the screen using OCR.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "whatsapp_open",
        "description": "Opens or brings WhatsApp Desktop application to front.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "whatsapp_search_contact",
        "description": "Searches for a contact on WhatsApp.",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {"type": "string", "description": "Name of contact"}
            },
            "required": ["contact_name"],
        },
    },
    {
        "name": "whatsapp_send_message",
        "description": "Sends a WhatsApp message to a contact in Tamil or English.",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {"type": "string", "description": "Contact name"},
                "message": {"type": "string", "description": "Message content"}
            },
            "required": ["contact_name", "message"],
        },
    },
    {
        "name": "whatsapp_read_chat",
        "description": "Reads recent messages from open WhatsApp chat.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "whatsapp_attach_file",
        "description": "Attaches a file (PDF, image, doc) to a WhatsApp contact.",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {"type": "string", "description": "Contact name"},
                "file_path": {"type": "string", "description": "Path to file"}
            },
            "required": ["contact_name", "file_path"],
        },
    },
    {
        "name": "browser_open",
        "description": "Opens a web URL in persistent browser using Playwright.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL to open"}
            },
            "required": ["url"],
        },
    },
    {
        "name": "browser_search",
        "description": "Searches Google/web for a search query.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search topic"}
            },
            "required": ["query"],
        },
    },
    {
        "name": "system_info",
        "description": "Gets telemetry on CPU, RAM, disk, OS, and battery.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "running_processes",
        "description": "Lists running system processes.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "lock_screen",
        "description": "Locks the Windows workstation screen.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "terminal_run",
        "description": "Executes shell command in Windows terminal.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to run"}
            },
            "required": ["command"],
        },
    },
    {
        "name": "file_delete",
        "description": "Deletes a file from local filesystem.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"}
            },
            "required": ["path"],
        },
    },
]
