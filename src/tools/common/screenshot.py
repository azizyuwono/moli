"""Screenshot utility — wraps browser pool for ad-hoc screenshots."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ScreenshotTool:
    def __init__(self, browser_pool=None) -> None:
        self._pool = browser_pool

    async def capture_url(self, url: str, name: str = "screenshot") -> Path | None:
        """Capture a screenshot of the given URL."""
        if not self._pool:
            logger.warning("BrowserPool not available for screenshot")
            return None
        try:
            async with self._pool.get_page(stealth=False) as page:
                await page.goto(url, wait_until="domcontentloaded")
                path = Path("data/screenshots") / f"{name}.png"
                path.parent.mkdir(parents=True, exist_ok=True)
                await page.screenshot(path=str(path), full_page=True)
                logger.info("Screenshot captured: %s", path)
                return path
        except Exception as exc:
            logger.error("Screenshot failed for %s: %s", url, exc)
            return None
