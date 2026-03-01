"""Indeed adapter for job search."""

import logging
from typing import Any
from urllib.parse import urlencode

from tools.browser.base_adapter import BaseAdapter
from tools.browser.anti_detection import AntiDetection

logger = logging.getLogger(__name__)

INDEED_BASE = "https://www.indeed.com"


class IndeedAdapter(BaseAdapter):
    site_name = "Indeed"

    async def login(self, credentials: dict[str, str]) -> bool:
        # Indeed uses Google/Email login; most job searching works without login
        return True

    async def search(self, query: str, location: str = "Remote", **filters) -> list[dict[str, Any]]:
        """Search Indeed jobs."""
        params = {
            "q": query,
            "l": location,
            "remotejok": "true",
            "sort": "date",
        }
        url = f"{INDEED_BASE}/jobs?{urlencode(params)}"

        async with self._pool.get_page() as page:
            if not await self.navigate_safely(page, url):
                return []

            await AntiDetection.human_scroll(page)

            jobs = []
            try:
                job_cards = await page.query_selector_all('[data-testid="slider_item"]')
                if not job_cards:
                    job_cards = await page.query_selector_all(".job_seen_beacon")

                for card in job_cards[:20]:
                    try:
                        title_el = await card.query_selector('[data-testid="jobTitle"]')
                        company_el = await card.query_selector('[data-testid="company-name"]')
                        location_el = await card.query_selector('[data-testid="text-location"]')
                        link_el = await card.query_selector("a[id^='job_']")

                        title = (await title_el.text_content() if title_el else "").strip()
                        company = (await company_el.text_content() if company_el else "").strip()
                        job_location = (await location_el.text_content() if location_el else "").strip()
                        href = await link_el.get_attribute("href") if link_el else ""
                        if href and not href.startswith("http"):
                            href = INDEED_BASE + href

                        if title:
                            jobs.append({
                                "title": title,
                                "company": company,
                                "location": job_location,
                                "url": href,
                                "source": "Indeed",
                            })
                    except Exception as exc:
                        self._warn("Error parsing job card: %s", exc)
            except Exception as exc:
                self._warn("Search error: %s", exc)

            self._log("Found %d jobs for '%s'", len(jobs), query)
            return jobs
