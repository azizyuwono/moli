"""MACD crossover strategy: buy on bullish cross, sell on bearish cross."""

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


class MACDCrossoverStrategy:
    """
    Buy when MACD line crosses above signal line (bullish cross).
    Sell when MACD crosses below signal line (bearish cross).
    """

    def __init__(
        self,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
        stop_loss_pct: float = 2.5,
        take_profit_pct: float = 5.0,
    ) -> None:
        self.fast = fast
        self.slow = slow
        self.signal_period = signal
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    def analyze(self, df: pd.DataFrame) -> StrategySignal:
        if df.empty or len(df) < self.slow + self.signal_period + 5:
            return StrategySignal("HOLD", 0.0, 0.0, 0.0, 0.0, "Insufficient data")

        macd_result = ta.macd(df["close"], fast=self.fast, slow=self.slow, signal=self.signal_period)
        if macd_result is None or macd_result.empty:
            return StrategySignal("HOLD", 0.0, 0.0, 0.0, 0.0, "MACD calculation failed")

        col_macd = f"MACD_{self.fast}_{self.slow}_{self.signal_period}"
        col_signal = f"MACDs_{self.fast}_{self.slow}_{self.signal_period}"

        macd_line = macd_result.get(col_macd)
        signal_line = macd_result.get(col_signal)

        if macd_line is None or signal_line is None:
            return StrategySignal("HOLD", 0.0, 0.0, 0.0, 0.0, "MACD columns not found")

        price = float(df["close"].iloc[-1])
        macd_now = float(macd_line.iloc[-1])
        signal_now = float(signal_line.iloc[-1])
        macd_prev = float(macd_line.iloc[-2])
        signal_prev = float(signal_line.iloc[-2])

        # Bullish crossover
        if macd_prev <= signal_prev and macd_now > signal_now:
            stop = price * (1 - self.stop_loss_pct / 100)
            target = price * (1 + self.take_profit_pct / 100)
            return StrategySignal(
                signal="BUY",
                confidence=0.7,
                entry_price=price,
                stop_loss=round(stop, 4),
                take_profit=round(target, 4),
                reason=f"MACD bullish crossover (MACD={macd_now:.4f}, Signal={signal_now:.4f})",
            )

        # Bearish crossover
        if macd_prev >= signal_prev and macd_now < signal_now:
            stop = price * (1 + self.stop_loss_pct / 100)
            target = price * (1 - self.take_profit_pct / 100)
            return StrategySignal(
                signal="SELL",
                confidence=0.7,
                entry_price=price,
                stop_loss=round(stop, 4),
                take_profit=round(target, 4),
                reason=f"MACD bearish crossover (MACD={macd_now:.4f}, Signal={signal_now:.4f})",
            )

        trend = "bullish" if macd_now > signal_now else "bearish"
        return StrategySignal(
            signal="HOLD",
            confidence=0.0,
            entry_price=price,
            stop_loss=0.0,
            take_profit=0.0,
            reason=f"MACD {trend} but no crossover signal",
        )
