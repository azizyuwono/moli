"""News fetcher via NewsAPI (100 req/day free). Fallback: RSS feeds."""

import logging
import os
from datetime import date

import requests

logger = logging.getLogger(__name__)

NEWSAPI_BASE = "https://newsapi.org/v2"
RSS_FEEDS = [
    "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "https://techcrunch.com/feed/",
]


class NewsFetcher:
    def __init__(self) -> None:
        self._api_key = os.getenv("NEWS_API_KEY", "")

    def get_top_headlines(self, topics: list[str] | None = None, count: int = 5) -> list[dict]:
        """Get top news headlines."""
        if self._api_key:
            return self._get_newsapi(topics, count)
        return self._get_rss(count)

    def _get_newsapi(self, topics: list[str] | None, count: int) -> list[dict]:
        query = " OR ".join(topics) if topics else "technology"
        try:
            resp = requests.get(
                f"{NEWSAPI_BASE}/everything",
                params={
                    "q": query,
                    "apiKey": self._api_key,
                    "pageSize": count,
                    "sortBy": "publishedAt",
                    "from": str(date.today()),
                    "language": "en",
                },
                timeout=10,
            )
            resp.raise_for_status()
            articles = resp.json().get("articles", [])
            return [
                {
                    "title": a["title"],
                    "source": a["source"]["name"],
                    "url": a["url"],
                    "summary": (a.get("description") or "")[:150],
                }
                for a in articles[:count]
                if a.get("title") and "[Removed]" not in a["title"]
            ]
        except Exception as exc:
            logger.warning("NewsAPI error: %s, falling back to RSS", exc)
            return self._get_rss(count)

    def _get_rss(self, count: int) -> list[dict]:
        articles = []
        for feed_url in RSS_FEEDS:
            try:
                import xml.etree.ElementTree as ET
                resp = requests.get(feed_url, timeout=10)
                root = ET.fromstring(resp.content)
                for item in root.findall(".//item")[:count]:
                    title_el = item.find("title")
                    link_el = item.find("link")
                    desc_el = item.find("description")
                    if title_el is not None and title_el.text:
                        articles.append({
                            "title": title_el.text,
                            "source": "RSS",
                            "url": link_el.text if link_el is not None else "",
                            "summary": (desc_el.text or "")[:150] if desc_el is not None else "",
                        })
                if len(articles) >= count:
                    break
            except Exception as exc:
                logger.warning("RSS fetch error (%s): %s", feed_url, exc)
        return articles[:count]

    def format(self, articles: list[dict]) -> str:
        if not articles:
            return "📰 No news available"
        lines = ["📰 *Top News:*"]
        for i, a in enumerate(articles, 1):
            lines.append(f"{i}. [{a['title']}]({a['url']}) — _{a['source']}_")
        return "\n".join(lines)
