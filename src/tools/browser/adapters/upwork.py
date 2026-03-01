"""Upwork adapter for freelance gig search and proposal submission."""

import logging
import os
from typing import Any
from urllib.parse import urlencode

from tools.browser.base_adapter import BaseAdapter
from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)

UPWORK_BASE = "https://www.upwork.com"


class UpworkAdapter(BaseAdapter):
    site_name = "Upwork"

    def __init__(self) -> None:
        super().__init__()
        self._logged_in = False

    async def login(self, credentials: dict[str, str]) -> bool:
        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, f"{UPWORK_BASE}/ab/account-security/login"):
                return False
            try:
                await self._actions.fill(page, "#login_username", credentials["email"])
                await self._actions.click(page, "#login_password_continue")
                await AntiDetection.random_delay(1000, 2000)
                await self._actions.fill(page, "#login_password", credentials["password"])
                await self._actions.click(page, "#login_control_continue")
                await self._actions.wait_for_navigation(page)

                self._logged_in = await self._actions.is_visible(page, '[data-test="nav-top-header"]')
                self._log("Login %s", "success" if self._logged_in else "failed")
                return self._logged_in
            except Exception as exc:
                self._warn("Login error: %s", exc)
                return False

    async def search(self, query: str, **filters) -> list[dict[str, Any]]:
        """Search Upwork for freelance gigs."""
        params = {
            "q": query,
            "sort": "recency",
            "page": "1",
        }
        url = f"{UPWORK_BASE}/nx/search/jobs?{urlencode(params)}"

        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, url):
                return []

            await AntiDetection.human_scroll(page)

            gigs = []
            try:
                job_tiles = await page.query_selector_all('[data-test="job-tile"]')
                for tile in job_tiles[:15]:
                    try:
                        title_el = await tile.query_selector('[data-test="job-tile-title"]')
                        desc_el = await tile.query_selector('[data-test="job-description-text"]')
                        budget_el = await tile.query_selector('[data-test="budget"]')
                        link_el = await tile.query_selector("a[href*='/jobs/']")

                        title = (await title_el.text_content() if title_el else "").strip()
                        description = (await desc_el.text_content() if desc_el else "").strip()
                        budget = (await budget_el.text_content() if budget_el else "").strip()
                        href = await link_el.get_attribute("href") if link_el else ""
                        if href and not href.startswith("http"):
                            href = UPWORK_BASE + href

                        if title:
                            gigs.append({
                                "title": title,
                                "description": description[:300],
                                "budget": budget,
                                "url": href,
                                "source": "Upwork",
                            })
                    except Exception as exc:
                        self._warn("Error parsing gig tile: %s", exc)
            except Exception as exc:
                self._warn("Search error: %s", exc)

            self._log("Found %d gigs for '%s'", len(gigs), query)
            return gigs

    async def submit_proposal(self, job_url: str, cover_letter: str, bid_amount: float | None = None) -> bool:
        """Submit a proposal to an Upwork job."""
        if not self._logged_in:
            self._warn("Not logged in, cannot submit proposal")
            return False

        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, job_url):
                return False
            try:
                apply_btn = await page.query_selector('[data-test="apply-button"]')
                if not apply_btn:
                    self._warn("No apply button found for: %s", job_url)
                    return False

                await apply_btn.click()
                await AntiDetection.random_delay(1000, 2000)

                # Fill cover letter
                cover_selector = '[data-test="cover-letter"] textarea, #cover-letter-area'
                if await self._actions.is_visible(page, cover_selector):
                    await self._actions.fill(page, cover_selector, cover_letter)

                # Set bid if provided
                if bid_amount:
                    bid_selector = '[data-test="bid-amount"] input, #hourly-rate'
                    if await self._actions.is_visible(page, bid_selector):
                        await self._actions.fill(page, bid_selector, str(bid_amount), human_like=False)

                # Submit
                submit_btn = await page.query_selector('[data-test="submit-proposal"]')
                if submit_btn:
                    await submit_btn.click()
                    await AntiDetection.random_delay(2000, 3000)
                    self._log("Proposal submitted to: %s", job_url)
                    return True
                return False
            except Exception as exc:
                self._warn("Proposal submission error: %s", exc)
                return False
