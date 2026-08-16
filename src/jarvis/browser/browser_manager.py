from __future__ import annotations

import os
import webbrowser
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

try:
    from playwright.async_api import async_playwright, BrowserContext, Page
except ImportError:
    async_playwright = None
    BrowserContext = None
    Page = None


@dataclass(slots=True)
class BrowserManager:
    user_data_dir: str = field(default_factory=lambda: os.path.join(os.getcwd(), "data", "browser_profile"))
    headless: bool = False
    _playwright: any = field(default=None, init=False)
    _context: any = field(default=None, init=False)
    _page: any = field(default=None, init=False)

    async def get_page(self) -> Page | None:
        """Returns current Playwright page, initializing persistent context if needed."""
        if async_playwright is None:
            return None

        if self._page and not self._page.is_closed():
            return self._page

        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            self._playwright = await async_playwright().start()
            self._context = await self._playwright.chromium.launch_persistent_context(
                user_data_dir=self.user_data_dir,
                headless=self.headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
            )
            pages = self._context.pages
            self._page = pages[0] if pages else await self._context.new_page()
            return self._page
        except Exception as e:
            logger.error(f"Failed to launch Playwright browser context: {e}")
            return None

    async def close(self) -> None:
        """Closes Playwright browser context."""
        try:
            if self._context:
                await self._context.close()
            if self._playwright:
                await self._playwright.stop()
        except Exception as e:
            logger.warning(f"Error closing Playwright context: {e}")
        finally:
            self._context = None
            self._playwright = None
            self._page = None
