"""Redis-backed portfolio tracker for positions and P&L."""

import logging
import time
from dataclasses import dataclass, asdict
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Position:
    symbol: str
    quantity: float
    avg_price: float
    side: str  # "long" | "short"
    opened_at: float = 0.0

    def current_value(self, current_price: float) -> float:
        return self.quantity * current_price

    def unrealized_pnl(self, current_price: float) -> float:
        cost = self.quantity * self.avg_price
        value = self.current_value(current_price)
        return value - cost if self.side == "long" else cost - value

    def unrealized_pnl_pct(self, current_price: float) -> float:
        cost = self.quantity * self.avg_price
        if cost == 0:
            return 0.0
        return (self.unrealized_pnl(current_price) / cost) * 100


class PortfolioTracker:
    def __init__(self, cache=None) -> None:
        self._cache = cache  # RedisCache

    def _load(self) -> dict[str, Any]:
        if self._cache:
            return self._cache.get_portfolio()
        return {}

    def _save(self, data: dict[str, Any]) -> None:
        if self._cache:
            self._cache.set_portfolio(data)

    def get_portfolio_value(self) -> float:
        return self._load().get("portfolio_value", 10000.0)  # default $10k paper

    def set_portfolio_value(self, value: float) -> None:
        data = self._load()
        data["portfolio_value"] = value
        self._save(data)

    def get_positions(self) -> dict[str, Position]:
        data = self._load()
        positions = {}
        for sym, pos_data in data.get("positions", {}).items():
            positions[sym] = Position(**pos_data)
        return positions

    def add_position(self, symbol: str, quantity: float, price: float, side: str = "long") -> None:
        data = self._load()
        positions = data.get("positions", {})
        if symbol in positions:
            existing = Position(**positions[symbol])
            total_qty = existing.quantity + quantity
            avg_price = ((existing.quantity * existing.avg_price) + (quantity * price)) / total_qty
            positions[symbol] = asdict(Position(symbol, total_qty, avg_price, side, existing.opened_at))
        else:
            positions[symbol] = asdict(Position(symbol, quantity, price, side, time.time()))
        data["positions"] = positions
        self._save(data)

    def close_position(self, symbol: str) -> Position | None:
        data = self._load()
        positions = data.get("positions", {})
        pos_data = positions.pop(symbol, None)
        if pos_data:
            data["positions"] = positions
            self._save(data)
            return Position(**pos_data)
        return None

    def get_exposure_pct(self, prices: dict[str, float]) -> float:
        """Total portfolio exposure as % of portfolio value."""
        portfolio_value = self.get_portfolio_value()
        if portfolio_value == 0:
            return 0.0
        total_exposure = sum(
            pos.current_value(prices.get(sym, pos.avg_price))
            for sym, pos in self.get_positions().items()
        )
        return (total_exposure / portfolio_value) * 100

    def get_trades_today(self) -> int:
        data = self._load()
        today = time.strftime("%Y-%m-%d")
        daily = data.get("daily_trades", {})
        return daily.get(today, 0)

    def increment_trades_today(self) -> None:
        data = self._load()
        today = time.strftime("%Y-%m-%d")
        daily = data.get("daily_trades", {})
        daily[today] = daily.get(today, 0) + 1
        data["daily_trades"] = daily
        self._save(data)

    def get_daily_pnl_pct(self) -> float:
        data = self._load()
        today = time.strftime("%Y-%m-%d")
        return data.get("daily_pnl", {}).get(today, 0.0)

    def update_daily_pnl(self, pnl_pct: float) -> None:
        data = self._load()
        today = time.strftime("%Y-%m-%d")
        daily_pnl = data.get("daily_pnl", {})
        daily_pnl[today] = daily_pnl.get(today, 0.0) + pnl_pct
        data["daily_pnl"] = daily_pnl
        self._save(data)

    def get_last_trade_time(self) -> float:
        return self._load().get("last_trade_time", 0.0)

    def update_last_trade_time(self) -> None:
        data = self._load()
        data["last_trade_time"] = time.time()
        self._save(data)
