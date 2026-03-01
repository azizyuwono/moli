"""Technical indicators using pandas-ta. Pure Python, no LLM cost."""

import logging
from dataclasses import dataclass
from typing import Literal

import pandas as pd
import pandas_ta as ta

logger = logging.getLogger(__name__)

Signal = Literal["BUY", "SELL", "HOLD"]


@dataclass
class AnalysisResult:
    symbol: str
    signal: Signal
    confidence: float  # 0.0 - 1.0
    rsi: float | None
    macd_signal: str | None  # "bullish_cross" | "bearish_cross" | "neutral"
    bb_position: str | None  # "above_upper" | "below_lower" | "inside"
    price: float
    reasons: list[str]


class TechnicalAnalysis:
    """RSI, MACD, Bollinger Bands analysis — zero LLM token cost."""

    @staticmethod
    def analyze(df: pd.DataFrame, symbol: str = "") -> AnalysisResult:
        """Run full technical analysis on OHLCV DataFrame."""
        if df.empty or len(df) < 30:
            return AnalysisResult(
                symbol=symbol, signal="HOLD", confidence=0.0,
                rsi=None, macd_signal=None, bb_position=None,
                price=0.0, reasons=["Insufficient data"]
            )

        price = float(df["close"].iloc[-1])
        reasons: list[str] = []
        buy_signals = 0
        sell_signals = 0

        # RSI (14)
        rsi_series = ta.rsi(df["close"], length=14)
        rsi = float(rsi_series.iloc[-1]) if rsi_series is not None and not rsi_series.empty else None

        if rsi is not None:
            if rsi < 30:
                buy_signals += 2
                reasons.append(f"RSI oversold ({rsi:.1f})")
            elif rsi < 40:
                buy_signals += 1
                reasons.append(f"RSI weak ({rsi:.1f})")
            elif rsi > 70:
                sell_signals += 2
                reasons.append(f"RSI overbought ({rsi:.1f})")
            elif rsi > 60:
                sell_signals += 1
                reasons.append(f"RSI strong ({rsi:.1f})")

        # MACD
        macd_result = ta.macd(df["close"])
        macd_signal_str = None
        if macd_result is not None and not macd_result.empty:
            macd_line = macd_result.get("MACD_12_26_9")
            signal_line = macd_result.get("MACDs_12_26_9")
            if macd_line is not None and signal_line is not None:
                macd_now = float(macd_line.iloc[-1])
                signal_now = float(signal_line.iloc[-1])
                macd_prev = float(macd_line.iloc[-2]) if len(macd_line) > 1 else macd_now
                signal_prev = float(signal_line.iloc[-2]) if len(signal_line) > 1 else signal_now

                if macd_prev <= signal_prev and macd_now > signal_now:
                    macd_signal_str = "bullish_cross"
                    buy_signals += 2
                    reasons.append("MACD bullish crossover")
                elif macd_prev >= signal_prev and macd_now < signal_now:
                    macd_signal_str = "bearish_cross"
                    sell_signals += 2
                    reasons.append("MACD bearish crossover")
                elif macd_now > signal_now:
                    macd_signal_str = "bullish"
                    buy_signals += 1
                    reasons.append("MACD above signal")
                else:
                    macd_signal_str = "bearish"
                    sell_signals += 1
                    reasons.append("MACD below signal")

        # Bollinger Bands (20, 2)
        bb_result = ta.bbands(df["close"], length=20, std=2)
        bb_position_str = None
        if bb_result is not None and not bb_result.empty:
            upper = bb_result.get("BBU_20_2.0")
            lower = bb_result.get("BBL_20_2.0")
            if upper is not None and lower is not None:
                upper_val = float(upper.iloc[-1])
                lower_val = float(lower.iloc[-1])
                if price > upper_val:
                    bb_position_str = "above_upper"
                    sell_signals += 1
                    reasons.append(f"Price above BB upper ({upper_val:.2f})")
                elif price < lower_val:
                    bb_position_str = "below_lower"
                    buy_signals += 1
                    reasons.append(f"Price below BB lower ({lower_val:.2f})")
                else:
                    bb_position_str = "inside"

        # Determine signal
        total = buy_signals + sell_signals
        if total == 0:
            signal: Signal = "HOLD"
            confidence = 0.5
        elif buy_signals > sell_signals:
            signal = "BUY"
            confidence = min(0.9, buy_signals / max(total, 5))
        elif sell_signals > buy_signals:
            signal = "SELL"
            confidence = min(0.9, sell_signals / max(total, 5))
        else:
            signal = "HOLD"
            confidence = 0.4

        if not reasons:
            reasons = ["Mixed signals — no clear direction"]

        return AnalysisResult(
            symbol=symbol,
            signal=signal,
            confidence=confidence,
            rsi=rsi,
            macd_signal=macd_signal_str,
            bb_position=bb_position_str,
            price=price,
            reasons=reasons,
        )

    @staticmethod
    def format_signal(result: AnalysisResult) -> str:
        """Format analysis result as Telegram message."""
        emoji = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}[result.signal]
        lines = [
            f"{emoji} *{result.symbol} — {result.signal}* (confidence: {result.confidence:.0%})",
            f"Price: ${result.price:,.2f}",
        ]
        if result.rsi is not None:
            lines.append(f"RSI: {result.rsi:.1f}")
        lines.append("\nReasons:")
        for reason in result.reasons:
            lines.append(f"• {reason}")
        return "\n".join(lines)
