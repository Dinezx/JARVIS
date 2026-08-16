from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("jarvis.audit")

SECRET_PATTERNS = [
    re.compile(r"(?i)(password|passwd|pwd)\s*=\s*['\"]?[^'\"]+['\"]?"),
    re.compile(r"(?i)(api[_-]?key|secret|token|bearer)\s*=\s*['\"]?[^'\"]+['\"]?"),
    re.compile(r"sk-[a-zA-Z0-9]{32,}"),
    re.compile(r"AQ\.[a-zA-Z0-9_-]{30,}"),
]


def redact_secrets(val: Any) -> Any:
    if isinstance(val, str):
        redacted = val
        for pat in SECRET_PATTERNS:
            redacted = pat.sub(r"\1=[REDACTED]", redacted)
        return redacted
    elif isinstance(val, dict):
        return {k: ("[REDACTED]" if any(s in k.lower() for s in ["password", "secret", "token", "key"]) else redact_secrets(v)) for k, v in val.items()}
    elif isinstance(val, list):
        return [redact_secrets(item) for item in val]
    return val


@dataclass(slots=True)
class AuditLogger:
    log_file_path: str = field(default_factory=lambda: os.path.join(os.getcwd(), "data", "audit.log"))

    def __post_init__(self):
        os.makedirs(os.path.dirname(self.log_file_path), exist_ok=True)

    def log_event(self, event_type: str, user_request: str, tool_name: str, args: dict[str, Any], result: Any, verified: bool) -> None:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "user_request": user_request,
            "tool": tool_name,
            "args": redact_secrets(args),
            "result": redact_secrets(result),
            "verified": verified,
        }
        
        log_line = json.dumps(entry, default=str)
        logger.info(f"AUDIT: {log_line}")

        try:
            with open(self.log_file_path, "a", encoding="utf-8") as f:
                f.write(log_line + "\n")
        except Exception as e:
            logger.error(f"Failed to write audit log: {e}")
