from __future__ import annotations

# Tool declarations for AI Function Calling
JARVIS_TOOLS = [
    {
        "name": "open_application",
        "description": "Opens a desktop application on Windows by friendly name (e.g., 'whatsapp', 'chrome', 'notepad', 'calculator', 'file explorer').",
        "parameters": {
            "type": "object",
            "properties": {
                "application": {
                    "type": "string",
                    "description": "Name of application to open",
                }
            },
            "required": ["application"],
        },
    },
    {
        "name": "send_whatsapp_message",
        "description": "Opens WhatsApp Desktop, searches for contact name, and sends a chat message (supports English & Tamil text).",
        "parameters": {
            "type": "object",
            "properties": {
                "contact": {
                    "type": "string",
                    "description": "Contact or group name in WhatsApp",
                },
                "message": {
                    "type": "string",
                    "description": "The exact message content to send",
                },
            },
            "required": ["contact", "message"],
        },
    },
    {
        "name": "read_whatsapp_messages",
        "description": "Verifies and reads recent or unread messages from WhatsApp Desktop.",
        "parameters": {
            "type": "object",
            "properties": {
                "contact": {
                    "type": "string",
                    "description": "Optional contact name to read messages from",
                }
            },
        },
    },
    {
        "name": "type_text",
        "description": "Types text into the currently active desktop window.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text string to type",
                },
                "press_enter": {
                    "type": "boolean",
                    "description": "Whether to press Enter key after typing",
                },
            },
            "required": ["text"],
        },
    },
    {
        "name": "press_key",
        "description": "Presses a keyboard key or hotkey combination (e.g. 'enter', 'tab', 'ctrl+c', 'alt+tab').",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "Key or hotkey combination",
                }
            },
            "required": ["key"],
        },
    },
    {
        "name": "focus_window",
        "description": "Brings a desktop window with matching title to front.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Window title to focus",
                }
            },
            "required": ["title"],
        },
    },
    {
        "name": "run_command",
        "description": "Executes a shell command in the system terminal.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "Shell command line to execute",
                }
            },
            "required": ["command"],
        },
    },
    {
        "name": "open_url",
        "description": "Opens a web page URL in the default web browser.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Web URL to open",
                }
            },
            "required": ["url"],
        },
    },
    {
        "name": "capture_screenshot",
        "description": "Captures a screenshot of the computer screen.",
        "parameters": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "delete_file",
        "description": "Deletes a file from the file system.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to file to delete",
                }
            },
            "required": ["path"],
        },
    },
]
