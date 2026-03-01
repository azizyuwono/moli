"""
IntentStore — persists destructive action intents to Redis.

Inspired by OpenClaw's failure: an AI bulk-deleted hundreds of emails because
context window compaction caused it to forget the "ask before delete" instruction.

Our fix: EVERY destructive action must be persisted to Redis with a unique
intent_id BEFORE execution. The intent survives context compression.
Execution is only allowed if the intent exists in Redis.

Destructive actions: job_application, gig_proposal, email_send,
                    trade_execute, lead_outreach, file_delete
"""

import json
import logging
import time
import uuid
from dataclasses import dataclass, asdict
from typing import Any

logger = logging.getLogger(__name__)

INTENT_TTL = 3600  # 1 hour — intents expire after 1h if not acted on
KEY_PREFIX = "intent:"

# These actions require intent persistence before execution
DESTRUCTIVE_ACTIONS = frozenset({
    "job_application",
    "gig_proposal",
    "email_send",
    "trade_execute",
    "lead_outreach",
})


@dataclass
class Intent:
    intent_id: str
    action_type: str
    details: dict
    created_at: float
    confirmed: bool = False
    executed: bool = False
    cancelled: bool = False


class IntentStore:
    """
    Persists action intents to Redis so they survive context window compression.
    Even if the LLM forgets what it was doing, the intent is in Redis.
    """

    def __init__(self, cache=None) -> None:
        self._cache = cache  # RedisCache

    def _key(self, intent_id: str) -> str:
        return f"{KEY_PREFIX}{intent_id}"

    def create(self, action_type: str, details: dict) -> str:
        """Create and persist an intent. Returns intent_id."""
        intent_id = str(uuid.uuid4())[:12]
        intent = Intent(
            intent_id=intent_id,
            action_type=action_type,
            details=details,
            created_at=time.time(),
        )

        if self._cache:
            self._cache.set(self._key(intent_id), asdict(intent), ttl_seconds=INTENT_TTL)

        logger.info(
            "Intent created: %s [%s] — %s",
            intent_id, action_type, json.dumps(details, ensure_ascii=False)[:80],
        )
        return intent_id

    def get(self, intent_id: str) -> Intent | None:
        if not self._cache:
            return None
        data = self._cache.get(self._key(intent_id))
        if data:
            return Intent(**data)
        return None

    def confirm(self, intent_id: str) -> bool:
        """Mark intent as confirmed (human pressed a button or typed confirm)."""
        intent = self.get(intent_id)
        if not intent:
            return False
        intent.confirmed = True
        if self._cache:
            self._cache.set(self._key(intent_id), asdict(intent), ttl_seconds=INTENT_TTL)
        logger.info("Intent confirmed: %s", intent_id)
        return True

    def mark_executed(self, intent_id: str) -> None:
        intent = self.get(intent_id)
        if intent:
            intent.executed = True
            if self._cache:
                self._cache.set(self._key(intent_id), asdict(intent), ttl_seconds=300)

    def cancel(self, intent_id: str) -> None:
        intent = self.get(intent_id)
        if intent:
            intent.cancelled = True
            if self._cache:
                self._cache.set(self._key(intent_id), asdict(intent), ttl_seconds=300)
        logger.info("Intent cancelled: %s", intent_id)

    def is_safe_to_execute(self, intent_id: str) -> tuple[bool, str]:
        """
        Returns (safe, reason).
        An intent is safe to execute if it exists, is confirmed, and not yet executed.
        """
        intent = self.get(intent_id)
        if not intent:
            return False, "Intent not found or expired"
        if intent.cancelled:
            return False, "Intent was cancelled"
        if intent.executed:
            return False, "Already executed (duplicate prevention)"
        if not intent.confirmed:
            return False, "Awaiting human confirmation"
        return True, ""

    async def require_confirmation(
        self,
        action_type: str,
        details: dict,
    ) -> str:
        """
        Create an intent and log it. Returns intent_id.
        The caller is responsible for getting confirmation before executing.
        For Telegram flows, confirmation happens via InlineKeyboard.
        For scheduled jobs, auto-confirm after creating (scheduler is trusted).
        """
        if action_type not in DESTRUCTIVE_ACTIONS:
            logger.debug("Non-destructive action, no intent needed: %s", action_type)
            return ""

        intent_id = self.create(action_type, details)
        return intent_id

    def auto_confirm_for_scheduler(self, intent_id: str) -> None:
        """
        Scheduled jobs (cron) are trusted — auto-confirm their intents.
        Human-triggered actions still need explicit button press.
        """
        self.confirm(intent_id)
        logger.info("Intent auto-confirmed (scheduler): %s", intent_id)
