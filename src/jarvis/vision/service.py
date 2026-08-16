from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
import logging

logger = logging.getLogger(__name__)

try:
    from PIL import Image, ImageGrab
except ImportError:
    Image = None
    ImageGrab = None


@dataclass(slots=True)
class VisionService:

    def analyze_screen(self, save_path: str | None = None) -> dict[str, Any]:
        """Captures active screen for vision analysis."""
        if ImageGrab is None:
            return {"success": False, "message": "Pillow (PIL) library not available"}

        try:
            screenshot = ImageGrab.grab()
            target_path = save_path or os.path.join(os.getcwd(), "data", "screen_analysis.png")
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            screenshot.save(target_path)
            width, height = screenshot.size

            return {
                "success": True,
                "message": f"Captured screen image ({width}x{height})",
                "path": target_path,
                "dimensions": {"width": width, "height": height},
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to capture screen: {e}"}
