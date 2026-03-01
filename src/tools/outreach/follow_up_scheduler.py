"""Follow-up email scheduler: Day 0, 3, 7 sequences."""

import logging
import time
from dataclasses import dataclass, asdict
from typing import Any

logger = logging.getLogger(__name__)

FOLLOW_UP_DAYS = [3, 7]  # Days after initial contact to follow up


@dataclass
class FollowUpTask:
    lead_id: str
    recipient_email: str
    recipient_name: str
    company: str
    send_at: float  # Unix timestamp
    sequence_step: int  # 0=initial, 1=first follow-up, 2=second
    sent: bool = False


class FollowUpScheduler:
    def __init__(self, cache=None) -> None:
        self._cache = cache  # RedisCache

    def _load_tasks(self) -> list[dict]:
        if self._cache:
            return self._cache.get("followup_tasks") or []
        return []

    def _save_tasks(self, tasks: list[dict]) -> None:
        if self._cache:
            self._cache.set("followup_tasks", tasks, ttl_seconds=86400 * 30)

    def schedule(self, lead: dict[str, Any], initial_sent_at: float | None = None) -> None:
        """Schedule follow-up emails for a lead after initial contact."""
        sent_at = initial_sent_at or time.time()
        tasks = self._load_tasks()

        for step, days in enumerate(FOLLOW_UP_DAYS, start=1):
            send_at = sent_at + (days * 86400)
            task = FollowUpTask(
                lead_id=lead.get("id", ""),
                recipient_email=lead.get("email", ""),
                recipient_name=lead.get("name", ""),
                company=lead.get("company", ""),
                send_at=send_at,
                sequence_step=step,
            )
            tasks.append(asdict(task))

        self._save_tasks(tasks)
        logger.info(
            "Scheduled %d follow-ups for %s at %s",
            len(FOLLOW_UP_DAYS), lead.get("name"), lead.get("company")
        )

    def get_due_tasks(self) -> list[FollowUpTask]:
        """Return tasks that are due to be sent now."""
        now = time.time()
        tasks = self._load_tasks()
        due = []
        for task_dict in tasks:
            task = FollowUpTask(**task_dict)
            if not task.sent and task.send_at <= now:
                due.append(task)
        return due

    def mark_sent(self, lead_id: str, step: int) -> None:
        """Mark a follow-up task as sent."""
        tasks = self._load_tasks()
        for task_dict in tasks:
            if task_dict.get("lead_id") == lead_id and task_dict.get("sequence_step") == step:
                task_dict["sent"] = True
        self._save_tasks(tasks)
