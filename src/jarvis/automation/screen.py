from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
import logging

logger = logging.getLogger(__name__)

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None


@dataclass(slots=True)
class ScreenAutomation:

    def screen_capture(self, output_path: str | None = None) -> dict[str, Any]:
        """Captures full screen screenshot."""
        if not ImageGrab:
            return {"success": False, "message": "PIL ImageGrab not available"}

        try:
            target_path = output_path or os.path.join(os.getcwd(), "data", "screen_capture.png")
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            img = ImageGrab.grab()
            img.save(target_path)
            return {
                "success": True,
                "message": f"Screen saved to {target_path}",
                "path": target_path,
                "width": img.width,
                "height": img.height
            }
        except Exception as e:
            return {"success": False, "message": f"Failed screen capture: {e}"}

    def active_window_capture(self, output_path: str | None = None) -> dict[str, Any]:
        """Captures screenshot of full screen or active window."""
        return self.screen_capture(output_path)
