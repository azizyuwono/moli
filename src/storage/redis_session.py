"""Redis-backed session storage for per-user conversation context."""

import json
import logging
import os
from typing import Any

import redis

logger = logging.getLogger(__name__)

SESSION_TTL = 3600 * 24  # 24 hours
KEY_PREFIX = "session:"


class RedisSession:
    def __init__(self) -> None:
        self._client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            password=os.getenv("REDIS_PASSWORD"),
            decode_responses=True,
        )

    def _key(self, user_id: int) -> str:
        return f"{KEY_PREFIX}{user_id}"

    def get(self, user_id: int) -> dict[str, Any]:
        raw = self._client.get(self._key(user_id))
        if raw:
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return {}
        return {}

    def set(self, user_id: int, data: dict[str, Any]) -> None:
        self._client.setex(self._key(user_id), SESSION_TTL, json.dumps(data))

    def update(self, user_id: int, updates: dict[str, Any]) -> dict[str, Any]:
        session = self.get(user_id)
        session.update(updates)
        self.set(user_id, session)
        return session

    def delete(self, user_id: int) -> None:
        self._client.delete(self._key(user_id))

    def get_field(self, user_id: int, field: str, default: Any = None) -> Any:
        return self.get(user_id).get(field, default)

    def set_field(self, user_id: int, field: str, value: Any) -> None:
        self.update(user_id, {field: value})

    def ping(self) -> bool:
        try:
            return self._client.ping()
        except redis.RedisError:
            return False
