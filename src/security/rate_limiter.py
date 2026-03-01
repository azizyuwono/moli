"""In-memory rate limiter per Telegram user."""

import time
import logging
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

# Allow up to MAX_CALLS within WINDOW_SECONDS per user
MAX_CALLS = 10
WINDOW_SECONDS = 60


class RateLimiter:
    def __init__(self, max_calls: int = MAX_CALLS, window_seconds: int = WINDOW_SECONDS) -> None:
        self._max_calls = max_calls
        self._window = window_seconds
        # user_id -> deque of timestamps
        self._history: dict[int, deque] = defaultdict(deque)

    def is_allowed(self, user_id: int) -> bool:
        now = time.monotonic()
        window_start = now - self._window
        history = self._history[user_id]

        # Drop timestamps outside the window
        while history and history[0] < window_start:
            history.popleft()

        if len(history) >= self._max_calls:
            logger.warning("Rate limit hit for user_id=%s", user_id)
            return False

        history.append(now)
        return True

    def remaining(self, user_id: int) -> int:
        """Returns how many calls remaining in current window."""
        now = time.monotonic()
        window_start = now - self._window
        history = self._history[user_id]
        while history and history[0] < window_start:
            history.popleft()
        return max(0, self._max_calls - len(history))
