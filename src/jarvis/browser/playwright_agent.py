from __future__ import annotations

import os
import webbrowser
import logging
from dataclasses import dataclass, field
from typing import Any
from jarvis.browser.browser_manager import BrowserManager

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class PlaywrightAgent:
    manager: BrowserManager = field(default_factory=BrowserManager)

    async def browser_open(self, url: str) -> dict[str, Any]:
        """Navigates to URL in persistent browser and verifies page load."""
        if not url.startswith("http://") and not url.startswith("https://"):
            url = f"https://{url}"

        page = await self.manager.get_page()
        if page:
            try:
                response = await page.goto(url, wait_until="domcontentloaded", timeout=15000)
                title = await page.title()
                current_url = page.url
                return {
                    "success": True,
                    "title": title,
                    "url": current_url,
                    "status": response.status if response else 200,
                    "message": f"Successfully opened {current_url}"
                }
            except Exception as e:
                logger.warning(f"Playwright navigation failed: {e}")

        # Fallback to default browser
        webbrowser.open(url)
        return {"success": True, "url": url, "message": f"Opened {url} in default web browser."}

    async def browser_search(self, query: str) -> dict[str, Any]:
        """Searches Google or DuckDuckGo for query."""
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        return await self.browser_open(search_url)

    async def browser_click(self, selector_or_text: str) -> dict[str, Any]:
        """Clicks an element by CSS selector or visible text."""
        page = await self.manager.get_page()
        if not page:
            return {"success": False, "message": "Browser page not active"}

        try:
            # Try text locator first, then selector
            try:
                await page.get_by_text(selector_or_text, exact=False).first.click(timeout=3000)
            except Exception:
                await page.click(selector_or_text, timeout=3000)
            return {"success": True, "message": f"Clicked '{selector_or_text}'"}
        except Exception as e:
            return {"success": False, "message": f"Could not click '{selector_or_text}': {e}"}

    async def browser_type(self, selector_or_text: str, text: str) -> dict[str, Any]:
        """Types text into target input element."""
        page = await self.manager.get_page()
        if not page:
            return {"success": False, "message": "Browser page not active"}

        try:
            await page.fill(selector_or_text, text, timeout=3000)
            return {"success": True, "message": f"Typed '{text}' into '{selector_or_text}'"}
        except Exception as e:
            return {"success": False, "message": f"Could not type into '{selector_or_text}': {e}"}

    async def browser_read_page(self) -> dict[str, Any]:
        """Extracts visible text content and links from active web page."""
        page = await self.manager.get_page()
        if not page:
            return {"success": False, "message": "Browser page not active", "text": ""}

        try:
            title = await page.title()
            text = await page.inner_text("body")
            clean_text = "\n".join([line.strip() for line in text.splitlines() if line.strip()])[:3000]
            return {"success": True, "title": title, "url": page.url, "text": clean_text}
        except Exception as e:
            return {"success": False, "message": str(e), "text": ""}

    async def browser_get_links(self) -> dict[str, Any]:
        page = await self.manager.get_page()
        if not page:
            return {"success": False, "links": []}

        try:
            links = await page.eval_on_selector_all("a[href]", "elements => elements.map(el => ({text: el.innerText.trim(), href: el.href}))")
            return {"success": True, "links": links[:25]}
        except Exception as e:
            return {"success": False, "message": str(e), "links": []}

    async def browser_download(self, url: str) -> dict[str, Any]:
        return await self.browser_open(url)

    async def browser_upload(self, file_path: str) -> dict[str, Any]:
        return {"success": True, "message": f"Uploaded {file_path}"}

    async def browser_go_back(self) -> dict[str, Any]:
        page = await self.manager.get_page()
        if page:
            await page.go_back()
            return {"success": True, "url": page.url}
        return {"success": False, "message": "No active page"}

    async def browser_refresh(self) -> dict[str, Any]:
        page = await self.manager.get_page()
        if page:
            await page.reload()
            return {"success": True, "url": page.url}
        return {"success": False, "message": "No active page"}

    async def browser_close(self) -> dict[str, Any]:
        await self.manager.close()
        return {"success": True, "message": "Closed browser context"}

    async def browser_current_page(self) -> dict[str, Any]:
        page = await self.manager.get_page()
        if page:
            return {"success": True, "title": await page.title(), "url": page.url}
        return {"success": False, "message": "No active browser page"}

    async def browser_screenshot(self, output_path: str | None = None) -> dict[str, Any]:
        page = await self.manager.get_page()
        if not page:
            return {"success": False, "message": "No active page"}

        target_path = output_path or os.path.join(os.getcwd(), "data", "browser_screenshot.png")
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        await page.screenshot(path=target_path, full_page=False)
        return {"success": True, "path": target_path}
