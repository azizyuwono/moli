"""
BrowserPool: manages a single Playwright browser instance on VPS (150MB RAM limit).
All adapter requests go through this pool — max 1 concurrent browser.
"""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)

HEADLESS = os.getenv("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30000"))


class BrowserPool:
    """Singleton pool — max 1 browser instance to stay within VPS RAM budget."""

    _instance: "BrowserPool | None" = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self._playwright = None
        self._browser: Browser | None = None
        self._semaphore = asyncio.Semaphore(1)  # 1 concurrent page at a time
        self._lock = asyncio.Lock()

    async def _ensure_browser(self) -> Browser:
        async with self._lock:
            if self._browser is None or not self._browser.is_connected():
                if self._playwright is None:
                    self._playwright = await async_playwright().start()
                self._browser = await self._playwright.chromium.launch(
                    headless=HEADLESS,
                    args=[
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-dev-shm-usage",
                        "--disable-gpu",
                        "--single-process",
                    ],
                )
                logger.info("Browser launched (headless=%s)", HEADLESS)
        return self._browser

    @asynccontextmanager
    async def get_page(self, stealth: bool = True) -> AsyncIterator[Page]:
        """Acquire a page, optionally with stealth patches."""
        async with self._semaphore:
            browser = await self._ensure_browser()
            context: BrowserContext = await browser.new_context(
                **AntiDetection.get_context_options()
            )
            try:
                page = await context.new_page()
                page.set_default_timeout(TIMEOUT)
                if stealth:
                    await AntiDetection.apply_stealth(page)
                yield page
            finally:
                await context.close()

    async def close(self) -> None:
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
        logger.info("Browser pool closed")
