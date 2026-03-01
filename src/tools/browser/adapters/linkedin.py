"""LinkedIn adapter for job search and lead scraping."""

import logging
from typing import Any

from tools.browser.base_adapter import BaseAdapter
from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)

LINKEDIN_BASE = "https://www.linkedin.com"


class LinkedInAdapter(BaseAdapter):
    site_name = "LinkedIn"

    async def login(self, credentials: dict[str, str]) -> bool:
        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, f"{LINKEDIN_BASE}/login"):
                return False
            try:
                await self._actions.fill(page, "#username", credentials["email"])
                await self._actions.fill(page, "#password", credentials["password"])
                await AntiDetection.random_delay(500, 1000)
                await self._actions.click(page, '[data-litms-control-urn="login-submit"]')
                await self._actions.wait_for_navigation(page)

                is_logged_in = await self._actions.is_visible(page, ".global-nav")
                self._log("Login %s", "success" if is_logged_in else "failed")
                return is_logged_in
            except Exception as exc:
                self._warn("Login error: %s", exc)
                return False

    async def search(self, query: str, location: str = "Remote", **filters) -> list[dict[str, Any]]:
        """Search LinkedIn Jobs and return job listings."""
        from urllib.parse import urlencode
        params = {
            "keywords": query,
            "location": location,
            "f_WT": "2",  # Remote filter
        }
        url = f"{LINKEDIN_BASE}/jobs/search?{urlencode(params)}"

        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, url):
                return []

            await AntiDetection.human_scroll(page)

            jobs = []
            try:
                job_cards = await page.query_selector_all(".job-card-container")
                for card in job_cards[:20]:
                    try:
                        title = await self._actions.get_text(page=None, selector="") or ""
                        # Get text directly from card element
                        title_el = await card.query_selector(".job-card-list__title")
                        company_el = await card.query_selector(".job-card-container__company-name")
                        location_el = await card.query_selector(".job-card-container__metadata-item")
                        link_el = await card.query_selector("a.job-card-list__title")

                        title = (await title_el.text_content() if title_el else "").strip()
                        company = (await company_el.text_content() if company_el else "").strip()
                        location = (await location_el.text_content() if location_el else "").strip()
                        link = await link_el.get_attribute("href") if link_el else ""
                        if link and not link.startswith("http"):
                            link = LINKEDIN_BASE + link

                        if title:
                            jobs.append({
                                "title": title,
                                "company": company,
                                "location": location,
                                "url": link,
                                "source": "LinkedIn",
                            })
                    except Exception as exc:
                        self._warn("Error parsing job card: %s", exc)
            except Exception as exc:
                self._warn("Error searching jobs: %s", exc)

            self._log("Found %d jobs for '%s'", len(jobs), query)
            return jobs

    async def search_leads(self, query: str, max_results: int = 20) -> list[dict[str, Any]]:
        """Search LinkedIn People for potential leads."""
        from urllib.parse import urlencode
        params = {"keywords": query, "origin": "GLOBAL_SEARCH_HEADER"}
        url = f"{LINKEDIN_BASE}/search/results/people?{urlencode(params)}"

        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, url):
                return []

            leads = []
            try:
                cards = await page.query_selector_all(".entity-result__item")
                for card in cards[:max_results]:
                    try:
                        name_el = await card.query_selector(".entity-result__title-text")
                        title_el = await card.query_selector(".entity-result__primary-subtitle")
                        company_el = await card.query_selector(".entity-result__secondary-subtitle")
                        link_el = await card.query_selector("a.app-aware-link")

                        name = (await name_el.text_content() if name_el else "").strip()
                        role = (await title_el.text_content() if title_el else "").strip()
                        company = (await company_el.text_content() if company_el else "").strip()
                        profile_url = await link_el.get_attribute("href") if link_el else ""

                        if name:
                            leads.append({
                                "name": name,
                                "role": role,
                                "company": company,
                                "profile_url": profile_url,
                                "source": "LinkedIn",
                            })
                    except Exception as exc:
                        self._warn("Error parsing lead card: %s", exc)
            except Exception as exc:
                self._warn("Error searching leads: %s", exc)

            self._log("Found %d leads for '%s'", len(leads), query)
            return leads
