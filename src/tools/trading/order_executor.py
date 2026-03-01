"""
Order executor with paper trading mode (default) and live mode.
Paper trading is the default — requires explicit TRADING_MODE=live to go live.
"""

import logging
import os
import time
from dataclasses import dataclass, field
from typing import Literal

logger = logging.getLogger(__name__)

OrderSide = Literal["BUY", "SELL"]
TradingMode = Literal["paper", "live"]

TRADING_MODE: TradingMode = os.getenv("TRADING_MODE", "paper").lower()  # type: ignore


@dataclass
class OrderResult:
    success: bool
    order_id: str
    symbol: str
    side: OrderSide
    quantity: float
    price: float
    value_usd: float
    mode: TradingMode
    error: str | None = None
    timestamp: float = field(default_factory=time.time)


class OrderExecutor:
    def __init__(self) -> None:
        self._mode: TradingMode = TRADING_MODE  # type: ignore
        self._paper_order_counter = 0
        self._binance = None

        if self._mode == "live":
            self._init_binance()
            logger.warning("OrderExecutor: LIVE TRADING MODE ACTIVE")
        else:
            logger.info("OrderExecutor: Paper trading mode")

    def _init_binance(self) -> None:
        try:
            from binance.client import Client
            self._binance = Client(
                os.getenv("BINANCE_API_KEY"),
                os.getenv("BINANCE_API_SECRET"),
                testnet=os.getenv("BINANCE_TESTNET", "true").lower() == "true",
            )
        except Exception as exc:
            logger.error("Failed to init Binance for live trading: %s", exc)
            logger.warning("Falling back to paper trading")
            self._mode = "paper"

    async def execute(
        self,
        symbol: str,
        side: OrderSide,
        quantity: float,
        price: float,
    ) -> OrderResult:
        """Execute an order. Routes to paper or live based on mode."""
        pair = f"{symbol.upper()}USDT" if not symbol.upper().endswith("USDT") else symbol.upper()

        if self._mode == "paper":
            return self._paper_execute(pair, side, quantity, price)
        return self._live_execute(pair, side, quantity, price)

    def _paper_execute(self, symbol: str, side: OrderSide, quantity: float, price: float) -> OrderResult:
        self._paper_order_counter += 1
        order_id = f"PAPER-{self._paper_order_counter:06d}"
        logger.info("PAPER ORDER: %s %s %.6f %s @ $%.2f", order_id, side, quantity, symbol, price)
        return OrderResult(
            success=True,
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,
            value_usd=quantity * price,
            mode="paper",
        )

    def _live_execute(self, symbol: str, side: OrderSide, quantity: float, price: float) -> OrderResult:
        if not self._binance:
            return OrderResult(
                success=False,
                order_id="",
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                value_usd=0,
                mode="live",
                error="Binance client not initialized",
            )
        try:
            order_fn = (
                self._binance.create_order if side == "BUY"
                else self._binance.create_order
            )
            result = order_fn(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=round(quantity, 6),
            )
            fill_price = float(result.get("fills", [{}])[0].get("price", price))
            return OrderResult(
                success=True,
                order_id=str(result["orderId"]),
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=fill_price,
                value_usd=quantity * fill_price,
                mode="live",
            )
        except Exception as exc:
            logger.error("Live order failed for %s: %s", symbol, exc)
            return OrderResult(
                success=False,
                order_id="",
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                value_usd=0,
                mode="live",
                error=str(exc),
            )

    @property
    def mode(self) -> TradingMode:
        return self._mode
