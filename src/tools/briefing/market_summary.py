"""Market summary for morning briefing."""

import logging

logger = logging.getLogger(__name__)

TRACKED_SYMBOLS = ["BTC", "ETH", "SOL"]


class MarketSummary:
    def __init__(self, market_data=None) -> None:
        self._market_data = market_data  # MarketData instance

    def get_summary(self) -> dict[str, float]:
        """Get current prices for tracked symbols."""
        if not self._market_data:
            return {}
        summary = {}
        for sym in TRACKED_SYMBOLS:
            price = self._market_data.get_current_price(sym)
            if price:
                summary[sym] = price
        return summary

    def format(self, prices: dict[str, float]) -> str:
        if not prices:
            return "📊 Market data unavailable"
        lines = ["📊 *Crypto Prices:*"]
        for sym, price in prices.items():
            lines.append(f"• {sym}: ${price:,.2f}")
        return "\n".join(lines)
