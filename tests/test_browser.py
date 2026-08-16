from __future__ import annotations

import pytest
from jarvis.browser.playwright_agent import PlaywrightAgent


@pytest.mark.asyncio
async def test_playwright_agent_methods():
    agent = PlaywrightAgent()
    res = await agent.browser_current_page()
    assert "success" in res
