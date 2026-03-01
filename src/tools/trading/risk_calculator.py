"""
Risk calculator with hard-coded safety limits.
These limits are NON-NEGOTIABLE and cannot be changed via config.
"""

import logging
import os
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Hard safety limits — read from env but capped at maximum safe values
MAX_POSITION_PCT = min(float(os.getenv("TRADING_MAX_POSITION_PCT", "5")), 10.0)   # Never > 10%
MAX_EXPOSURE_PCT = min(float(os.getenv("TRADING_MAX_EXPOSURE_PCT", "20")), 30.0)  # Never > 30%
MAX_DAILY_LOSS_PCT = min(float(os.getenv("TRADING_MAX_DAILY_LOSS_PCT", "3")), 5.0) # Never > 5%
MAX_TRADES_PER_DAY = min(int(os.getenv("TRADING_MAX_TRADES_PER_DAY", "5")), 10)
MIN_INTERVAL_MINUTES = max(int(os.getenv("TRADING_MIN_INTERVAL_MINUTES", "30")), 15)


@dataclass
class PositionSize:
    allowed: bool
    quantity: float
    value_usd: float
    reason: str | None = None


class RiskCalculator:
    def __init__(self, portfolio_tracker=None) -> None:
        self._portfolio = portfolio_tracker

    def calculate_position_size(
        self,
        symbol: str,
        price: float,
        portfolio_value: float,
        current_exposure_pct: float,
    ) -> PositionSize:
        """
        Calculate safe position size given portfolio constraints.
        Returns quantity to buy/sell in base asset units.
        """
        if portfolio_value <= 0:
            return PositionSize(allowed=False, quantity=0, value_usd=0, reason="Portfolio value not set")

        # Check exposure limit
        remaining_exposure = MAX_EXPOSURE_PCT - current_exposure_pct
        if remaining_exposure <= 0:
            return PositionSize(
                allowed=False, quantity=0, value_usd=0,
                reason=f"Max exposure reached ({MAX_EXPOSURE_PCT}%)"
            )

        # Position size: min of max_position and remaining exposure
        position_pct = min(MAX_POSITION_PCT, remaining_exposure)
        position_value = portfolio_value * (position_pct / 100)
        quantity = position_value / price

        return PositionSize(
            allowed=True,
            quantity=round(quantity, 6),
            value_usd=round(position_value, 2),
        )

    def check_daily_loss_limit(self, daily_pnl_pct: float) -> bool:
        """Returns True if trading should continue, False if daily loss limit hit."""
        if daily_pnl_pct <= -MAX_DAILY_LOSS_PCT:
            logger.warning(
                "Daily loss limit hit: %.2f%% (limit: %.2f%%)",
                daily_pnl_pct, MAX_DAILY_LOSS_PCT
            )
            return False
        return True

    def check_trade_frequency(self, trades_today: int, minutes_since_last: float) -> tuple[bool, str]:
        """Returns (allowed, reason)."""
        if trades_today >= MAX_TRADES_PER_DAY:
            return False, f"Max trades/day reached ({MAX_TRADES_PER_DAY})"
        if minutes_since_last < MIN_INTERVAL_MINUTES:
            remaining = MIN_INTERVAL_MINUTES - minutes_since_last
            return False, f"Wait {remaining:.0f} more minutes between trades"
        return True, ""

    def format_risk_summary(
        self,
        portfolio_value: float,
        position_value: float,
        position_pct: float,
        exposure_pct: float,
    ) -> str:
        """Format risk metrics for Telegram approval message."""
        return (
            f"💰 Portfolio: ${portfolio_value:,.2f}\n"
            f"📊 Position: ${position_value:,.2f} ({position_pct:.1f}%)\n"
            f"⚡ Total exposure: {exposure_pct:.1f}% / {MAX_EXPOSURE_PCT}%\n"
            f"🛡 Daily loss limit: {MAX_DAILY_LOSS_PCT}%"
        )
