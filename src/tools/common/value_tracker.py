"""
ValueTracker — economic ROI accountability per agent action.

Inspired by ClawWork: agents should justify their cost with measurable value.
Every action has a cost (LLM tokens) and a value (real-world outcome).

Stored in Redis, persists across restarts.
Report visible via /status command.

Usage:
    tracker.record_action("job_application")   # after apply
    tracker.record_outcome("job_application", value_usd=5000, note="Offer received")
"""

import logging
import time
from dataclasses import dataclass, asdict
from typing import Optional

logger = logging.getLogger(__name__)

KEY_PREFIX = "value:summary:"

# Estimated LLM cost per action (Claude Opus 4.6: $15/MTok in, $75/MTok out)
# Based on typical token usage per action type
ESTIMATED_COST_USD: dict[str, float] = {
    "job_application": 0.068,   # ~2 000 in + 500 out tokens
    "gig_proposal":    0.030,   # ~1 000 in + 200 out tokens
    "briefing":        0.030,   # ~500 in + 300 out tokens
    "trade_execute":   0.008,   # ~400 in + 100 out (mostly pure Python)
    "lead_outreach":   0.020,   # ~800 in + 150 out tokens
    "conversation":    0.006,   # ~300 in + 100 out tokens
}

ALL_ACTION_TYPES = list(ESTIMATED_COST_USD.keys())


@dataclass
class ActionSummary:
    action_type: str
    count: int
    cost_usd: float
    value_usd: float
    last_action_at: float = 0.0

    @property
    def roi_pct(self) -> Optional[float]:
        """ROI % relative to cost. None if no cost recorded."""
        if self.cost_usd <= 0:
            return None
        return ((self.value_usd - self.cost_usd) / self.cost_usd) * 100

    @property
    def net_usd(self) -> float:
        return self.value_usd - self.cost_usd


class ValueTracker:
    """
    Tracks economic cost vs. value for each agent action type.
    Redis-backed; no TTL (economic data persists indefinitely).
    """

    def __init__(self, cache=None) -> None:
        self._cache = cache

    def _key(self, action_type: str) -> str:
        return f"{KEY_PREFIX}{action_type}"

    def _load(self, action_type: str) -> ActionSummary:
        if self._cache:
            data = self._cache.get(self._key(action_type))
            if data:
                return ActionSummary(**data)
        return ActionSummary(
            action_type=action_type,
            count=0,
            cost_usd=0.0,
            value_usd=0.0,
        )

    def _save(self, summary: ActionSummary) -> None:
        if not self._cache:
            return
        # 1-year TTL — effectively permanent for this use case
        self._cache.set(self._key(summary.action_type), asdict(summary), ttl_seconds=365 * 24 * 3600)

    def record_action(self, action_type: str, cost_usd: Optional[float] = None) -> None:
        """
        Record that an action was executed. Increments count and accumulated cost.
        Call this immediately after a successful destructive/expensive action.
        """
        cost = cost_usd if cost_usd is not None else ESTIMATED_COST_USD.get(action_type, 0.01)
        summary = self._load(action_type)
        summary.count += 1
        summary.cost_usd = round(summary.cost_usd + cost, 6)
        summary.last_action_at = time.time()
        self._save(summary)
        logger.debug(
            "ValueTracker: %s action #%d, cost=$%.4f, total_cost=$%.4f",
            action_type, summary.count, cost, summary.cost_usd,
        )

    def record_outcome(self, action_type: str, value_usd: float, note: str = "") -> None:
        """
        Record a confirmed economic outcome (offer received, contract won, trade P&L).
        Call when a positive real-world result is confirmed.
        """
        if value_usd <= 0:
            return
        summary = self._load(action_type)
        summary.value_usd = round(summary.value_usd + value_usd, 2)
        self._save(summary)
        logger.info(
            "ValueTracker: %s outcome $%.2f recorded%s",
            action_type, value_usd, f" ({note})" if note else "",
        )

    def get_summary(self, action_type: str) -> ActionSummary:
        return self._load(action_type)

    def get_all_summaries(self) -> list[ActionSummary]:
        """Return summaries for all action types that have at least one recorded action."""
        return [s for s in (self._load(a) for a in ALL_ACTION_TYPES) if s.count > 0]

    def format_report(self) -> str:
        """Formatted ROI report for Telegram /status."""
        summaries = self.get_all_summaries()
        if not summaries:
            return "_No actions tracked yet._"

        lines = ["📊 *Economic Accountability*\n"]
        total_cost = 0.0
        total_value = 0.0

        for s in summaries:
            roi_str = f"{s.roi_pct:+.0f}%" if s.roi_pct is not None else "—"
            lines.append(
                f"• *{s.action_type}*: {s.count}× | "
                f"Cost ${s.cost_usd:.3f} | Value ${s.value_usd:.2f} | ROI {roi_str}"
            )
            total_cost += s.cost_usd
            total_value += s.value_usd

        net = total_value - total_cost
        net_str = f"${net:+.2f}"
        lines.append(f"\n*Total cost*: ${total_cost:.3f} → *Value*: ${total_value:.2f} | *Net*: {net_str}")
        return "\n".join(lines)
