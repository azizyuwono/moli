"""Redis-backed cache for API responses (market data, weather, news)."""

import json
import logging
import os
from typing import Any

import redis

logger = logging.getLogger(__name__)

KEY_PREFIX = "cache:"


class RedisCache:
    def __init__(self) -> None:
        self._client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            password=os.getenv("REDIS_PASSWORD"),
            decode_responses=True,
        )

    def get(self, key: str) -> Any | None:
        raw = self._client.get(f"{KEY_PREFIX}{key}")
        if raw:
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return raw
        return None

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        self._client.setex(f"{KEY_PREFIX}{key}", ttl_seconds, json.dumps(value))

    def delete(self, key: str) -> None:
        self._client.delete(f"{KEY_PREFIX}{key}")

    def get_or_fetch(self, key: str, fetch_fn, ttl_seconds: int = 300) -> Any:
        """Return cached value or call fetch_fn() and cache the result."""
        cached = self.get(key)
        if cached is not None:
            logger.debug("Cache hit: %s", key)
            return cached
        value = fetch_fn()
        if value is not None:
            self.set(key, value, ttl_seconds)
        return value

    # Semantic cache helpers for LLM responses
    def get_llm_response(self, prompt_hash: str) -> str | None:
        return self.get(f"llm:{prompt_hash}")

    def set_llm_response(self, prompt_hash: str, response: str, ttl_seconds: int = 3600) -> None:
        self.set(f"llm:{prompt_hash}", response, ttl_seconds)

    # Portfolio storage in Redis
    def get_portfolio(self) -> dict[str, Any]:
        return self.get("portfolio") or {}

    def set_portfolio(self, portfolio: dict[str, Any]) -> None:
        self.set("portfolio", portfolio, ttl_seconds=86400 * 30)
