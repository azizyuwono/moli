"""RSI mean-reversion strategy: buy oversold, sell overbought."""

import logging
from dataclasses import dataclass
from typing import Literal

import pandas as pd
import pandas_ta as ta

logger = logging.getLogger(__name__)

Signal = Literal["BUY", "SELL", "HOLD"]


@dataclass
class StrategySignal:
    signal: Signal
    confidence: float
    entry_price: float
    stop_loss: float
    take_profit: float
    reason: str


class RSIReversalStrategy:
    """
    Buy when RSI < oversold threshold, sell when > overbought.
    Stop loss: 2% below entry. Take profit: 4% above entry (2:1 RR).
    """

    def __init__(
        self,
        oversold: float = 30.0,
        overbought: float = 70.0,
        period: int = 14,
        stop_loss_pct: float = 2.0,
        take_profit_pct: float = 4.0,
    ) -> None:
        self.oversold = oversold
        self.overbought = overbought
        self.period = period
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    def analyze(self, df: pd.DataFrame) -> StrategySignal:
        if df.empty or len(df) < self.period + 5:
            return StrategySignal("HOLD", 0.0, 0.0, 0.0, 0.0, "Insufficient data")

        rsi = ta.rsi(df["close"], length=self.period)
        current_rsi = float(rsi.iloc[-1])
        price = float(df["close"].iloc[-1])

        if current_rsi < self.oversold:
            confidence = (self.oversold - current_rsi) / self.oversold
            stop = price * (1 - self.stop_loss_pct / 100)
            target = price * (1 + self.take_profit_pct / 100)
            return StrategySignal(
                signal="BUY",
                confidence=min(confidence, 0.9),
                entry_price=price,
                stop_loss=round(stop, 4),
                take_profit=round(target, 4),
                reason=f"RSI oversold at {current_rsi:.1f} (< {self.oversold})",
            )

        if current_rsi > self.overbought:
            confidence = (current_rsi - self.overbought) / (100 - self.overbought)
            stop = price * (1 + self.stop_loss_pct / 100)
            target = price * (1 - self.take_profit_pct / 100)
            return StrategySignal(
                signal="SELL",
                confidence=min(confidence, 0.9),
                entry_price=price,
                stop_loss=round(stop, 4),
                take_profit=round(target, 4),
                reason=f"RSI overbought at {current_rsi:.1f} (> {self.overbought})",
            )

        return StrategySignal(
            signal="HOLD",
            confidence=0.0,
            entry_price=price,
            stop_loss=0.0,
            take_profit=0.0,
            reason=f"RSI neutral at {current_rsi:.1f}",
        )
