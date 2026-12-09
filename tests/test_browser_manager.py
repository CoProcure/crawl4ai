from unittest.mock import AsyncMock, MagicMock

import pytest

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.browser_manager import BrowserManager


@pytest.mark.asyncio
async def test_run_user_agent_applies_to_that_crawl_only(local_site):
    browser_config = BrowserConfig()
    default_user_agent = browser_config.user_agent

    async with AsyncWebCrawler(config=browser_config) as crawler:
        with_run_user_agent = await crawler.arun(
            local_site.url("/user-agent"), config=CrawlerRunConfig(user_agent="RunAgent/1.0")
        )
        without_run_user_agent = await crawler.arun(local_site.url("/user-agent"))

    assert "RunAgent/1.0" in with_run_user_agent.html
    assert default_user_agent in without_run_user_agent.html
    assert "RunAgent/1.0" not in without_run_user_agent.html
    assert browser_config.user_agent == default_user_agent


@pytest.mark.asyncio
async def test_each_run_user_agent_gets_its_own_context(local_site):
    async with AsyncWebCrawler(config=BrowserConfig()) as crawler:
        first = await crawler.arun(
            local_site.url("/user-agent"), config=CrawlerRunConfig(user_agent="First/1.0")
        )
        second = await crawler.arun(
            local_site.url("/user-agent"), config=CrawlerRunConfig(user_agent="Second/1.0")
        )

    assert "First/1.0" in first.html
    assert "Second/1.0" in second.html


@pytest.mark.asyncio
async def test_close_stops_playwright_when_closing_the_browser_fails():
    manager = BrowserManager(BrowserConfig(), logger=MagicMock())
    manager.browser = MagicMock(close=AsyncMock(side_effect=RuntimeError("browser died")))
    playwright = MagicMock(stop=AsyncMock())
    manager.playwright = playwright

    with pytest.raises(RuntimeError, match="browser died"):
        await manager.close()

    playwright.stop.assert_awaited_once()
    assert manager.playwright is None
