"""Abstract base class for all site-specific browser adapters."""

import logging
from abc import ABC, abstractmethod
from typing import Any

from tools.browser.browser_pool import BrowserPool
from tools.browser.action_registry import ActionRegistry
from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)


class BaseAdapter(ABC):
    """
    All site adapters (LinkedIn, Indeed, Upwork, etc.) inherit from this.
    Provides access to BrowserPool, ActionRegistry, and AntiDetection.
    """

    def __init__(self) -> None:
        self._pool = BrowserPool()
        self._actions = ActionRegistry()
        self._anti = AntiDetection()

    @property
    @abstractmethod
    def site_name(self) -> str:
        """Human-readable site name, e.g. 'LinkedIn'"""

    @abstractmethod
    async def login(self, credentials: dict[str, str]) -> bool:
        """
        Log in to the site. Return True if successful.
        Credentials dict contains site-specific keys (email, password, etc.)
        """

    @abstractmethod
    async def search(self, query: str, **filters) -> list[dict[str, Any]]:
        """
        Run a search on the site and return a list of result dicts.
        Each dict should have at least: title, url, company/poster.
        """

    async def navigate_safely(self, page, url: str, max_retries: int = 3) -> bool:
        """Navigate to URL with retry on failure."""
        for attempt in range(max_retries):
            try:
                await page.goto(url, wait_until="domcontentloaded")
                await AntiDetection.random_delay(1000, 2000)
                return True
            except Exception as exc:
                logger.warning(
                    "%s: Navigation failed (attempt %d/%d): %s",
                    self.site_name, attempt + 1, max_retries, exc
                )
                if attempt == max_retries - 1:
                    return False
                await AntiDetection.random_delay(2000, 5000)
        return False

    def _log(self, msg: str, *args) -> None:
        logger.info(f"[{self.site_name}] {msg}", *args)

    def _warn(self, msg: str, *args) -> None:
        logger.warning(f"[{self.site_name}] {msg}", *args)
