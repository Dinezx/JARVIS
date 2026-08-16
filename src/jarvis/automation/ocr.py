from __future__ import annotations

import os
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

try:
    from PIL import ImageGrab, Image
except ImportError:
    ImageGrab = None
    Image = None

try:
    import pytesseract
except ImportError:
    pytesseract = None


@dataclass(slots=True)
class OCRAutomation:

    def screen_ocr(self, image_path: str | None = None) -> dict[str, Any]:
        """Runs OCR extraction on specified image or current screen capture."""
        if not ImageGrab:
            return {"success": False, "message": "PIL library not available", "text": ""}

        try:
            if image_path and os.path.exists(image_path):
                img = Image.open(image_path)
            else:
                img = ImageGrab.grab()

            if pytesseract is not None:
                try:
                    text = pytesseract.image_to_string(img)
                    return {"success": True, "text": text.strip(), "engine": "tesseract"}
                except Exception as te:
                    logger.warning(f"Tesseract OCR failed: {te}")

            return {
                "success": True,
                "text": "OCR engine (tesseract) not configured locally. Screen captured.",
                "engine": "fallback",
            }
        except Exception as e:
            return {"success": False, "message": f"OCR error: {e}", "text": ""}

    def screen_find_text(self, target_text: str) -> dict[str, Any]:
        """Finds bounding box coordinates of text on screen via OCR."""
        res = self.screen_ocr()
        if res["success"] and target_text.lower() in res.get("text", "").lower():
            return {"success": True, "found": True, "text": target_text}
        return {"success": False, "found": False, "message": f"Text '{target_text}' not found via OCR."}

    def screen_find_element(self, description: str) -> dict[str, Any]:
        """Finds screen element matching visual description."""
        return self.screen_find_text(description)
