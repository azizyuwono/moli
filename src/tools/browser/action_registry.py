"""Reusable browser actions shared across all adapters."""

import logging
from pathlib import Path

from playwright.async_api import Page

from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)


class ActionRegistry:
    """Collection of reusable browser actions."""

    @staticmethod
    async def click(page: Page, selector: str, delay: bool = True) -> None:
        await page.wait_for_selector(selector, state="visible")
        if delay:
            await AntiDetection.random_delay(200, 800)
        await page.click(selector)

    @staticmethod
    async def fill(page: Page, selector: str, value: str, human_like: bool = True) -> None:
        await page.wait_for_selector(selector, state="visible")
        await page.fill(selector, "")  # clear first
        if human_like:
            await AntiDetection.human_type(page, selector, value)
        else:
            await page.fill(selector, value)

    @staticmethod
    async def select_option(page: Page, selector: str, value: str) -> None:
        await page.wait_for_selector(selector)
        await page.select_option(selector, value=value)

    @staticmethod
    async def screenshot(page: Page, name: str = "screenshot") -> Path:
        path = Path("data/screenshots") / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        await page.screenshot(path=str(path), full_page=True)
        logger.info("Screenshot saved: %s", path)
        return path

    @staticmethod
    async def wait_for_navigation(page: Page, timeout: int = 10000) -> None:
        await page.wait_for_load_state("networkidle", timeout=timeout)

    @staticmethod
    async def get_text(page: Page, selector: str) -> str:
        element = await page.query_selector(selector)
        if element:
            return (await element.text_content() or "").strip()
        return ""

    @staticmethod
    async def get_all_texts(page: Page, selector: str) -> list[str]:
        elements = await page.query_selector_all(selector)
        texts = []
        for el in elements:
            text = await el.text_content()
            if text:
                texts.append(text.strip())
        return texts

    @staticmethod
    async def get_attribute(page: Page, selector: str, attribute: str) -> str:
        element = await page.query_selector(selector)
        if element:
            return await element.get_attribute(attribute) or ""
        return ""

    @staticmethod
    async def is_visible(page: Page, selector: str) -> bool:
        try:
            return await page.is_visible(selector)
        except Exception:
            return False

    @staticmethod
    async def upload_file(page: Page, selector: str, file_path: str) -> None:
        await page.set_input_files(selector, file_path)
        logger.info("File uploaded: %s", file_path)
