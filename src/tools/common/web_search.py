"""Free web search via DuckDuckGo (unlimited). No API key needed."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class WebSearch:
    def search(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        """Search the web using DuckDuckGo."""
        try:
            from duckduckgo_search import DDGS
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", "")[:200],
                    })
            return results
        except Exception as exc:
            logger.error("Web search failed: %s", exc)
            return []

    def search_news(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        """Search news via DuckDuckGo news."""
        try:
            from duckduckgo_search import DDGS
            results = []
            with DDGS() as ddgs:
                for r in ddgs.news(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("url", ""),
                        "source": r.get("source", ""),
                        "date": r.get("date", ""),
                        "snippet": r.get("body", "")[:200],
                    })
            return results
        except Exception as exc:
            logger.error("News search failed: %s", exc)
            return []

    def format_results(self, results: list[dict]) -> str:
        if not results:
            return "No results found."
        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. [{r['title']}]({r['url']})\n   {r['snippet']}")
        return "\n\n".join(lines)
