"""
Trading Crew: MarketAnalyst -> RiskManager -> Telegram approval -> OrderExecutor.
Full 3-layer safety: Strategy (Python) -> Risk (Python) -> Approval (Human-in-loop).
"""

import asyncio
import logging
import os
import time
import uuid
from typing import TYPE_CHECKING

from crewai import Crew, Task

from agents.market_analyst import make_market_analyst
from agents.risk_manager import make_risk_manager
from tools.trading.market_data import MarketData
from tools.trading.technical_analysis import TechnicalAnalysis
from tools.trading.risk_calculator import RiskCalculator
from tools.trading.order_executor import OrderExecutor
from tools.trading.portfolio_tracker import PortfolioTracker

logger = logging.getLogger(__name__)

APPROVAL_TIMEOUT = int(os.getenv("TRADING_APPROVAL_TIMEOUT_SECONDS", "900"))


class TradingCrew:
    def __init__(self, cache=None, sheets_logger=None) -> None:
        self._market_data = MarketData(cache)
        self._ta = TechnicalAnalysis()
        self._portfolio = PortfolioTracker(cache)
        self._risk_calc = RiskCalculator(self._portfolio)
        self._executor = OrderExecutor()
        self._sheets_logger = sheets_logger
        self._analyst = make_market_analyst()
        self._risk_manager = make_risk_manager()

        # Pending trades awaiting Telegram approval
        self._pending_trades: dict[str, dict] = {}
        self._trading_stopped = False

    def is_stopped(self) -> bool:
        return self._trading_stopped

    def kill_switch(self) -> None:
        self._trading_stopped = True
        self._pending_trades.clear()
        logger.warning("Trading kill switch activated")

    def resume_trading(self) -> None:
        self._trading_stopped = False

    async def get_trade_signal(self, symbol: str, chat_id: int, context) -> dict:
        """
        Run technical analysis (Python, free), validate risk (Python, free),
        then create an approval message with InlineKeyboard.
        """
        if self._trading_stopped:
            return {"message": "🛑 Trading is stopped. Use `/trade resume` to re-enable.", "keyboard": None}

        # Layer 1: Technical Analysis (pure Python, zero LLM cost)
        df = self._market_data.get_crypto_ohlcv(symbol)
        if df.empty:
            return {"message": f"❌ No market data for {symbol}", "keyboard": None}

        analysis = self._ta.analyze(df, symbol)
        signal_text = self._ta.format_signal(analysis)

        if analysis.signal == "HOLD":
            return {"message": f"{signal_text}\n\n_No trade action needed._", "keyboard": None}

        # Layer 2: Risk Check (pure Python, zero LLM cost)
        portfolio_value = self._portfolio.get_portfolio_value()
        exposure_pct = self._portfolio.get_exposure_pct({symbol: analysis.price})
        position = self._risk_calc.calculate_position_size(
            symbol, analysis.price, portfolio_value, exposure_pct
        )

        if not position.allowed:
            return {"message": f"{signal_text}\n\n⛔ Risk check failed: {position.reason}", "keyboard": None}

        trades_today = self._portfolio.get_trades_today()
        last_trade = self._portfolio.get_last_trade_time()
        minutes_since_last = (time.time() - last_trade) / 60
        freq_ok, freq_reason = self._risk_calc.check_trade_frequency(trades_today, minutes_since_last)
        if not freq_ok:
            return {"message": f"{signal_text}\n\n⛔ Frequency limit: {freq_reason}", "keyboard": None}

        daily_pnl = self._portfolio.get_daily_pnl_pct()
        if not self._risk_calc.check_daily_loss_limit(daily_pnl):
            self.kill_switch()
            return {"message": "🛑 Daily loss limit hit (3%). Trading auto-stopped for 24h.", "keyboard": None}

        # Create pending trade
        trade_id = str(uuid.uuid4())[:8]
        self._pending_trades[trade_id] = {
            "symbol": symbol,
            "side": analysis.signal,
            "quantity": position.quantity,
            "price": analysis.price,
            "created_at": time.time(),
        }

        # Schedule expiry
        asyncio.create_task(self._expire_trade(trade_id))

        from bot.keyboards import trade_approval_keyboard
        risk_summary = self._risk_calc.format_risk_summary(
            portfolio_value, position.value_usd,
            (position.value_usd / portfolio_value * 100) if portfolio_value else 0,
            exposure_pct,
        )

        message = (
            f"{signal_text}\n\n"
            f"📐 *Proposed Trade:*\n"
            f"Action: {analysis.signal} {symbol}\n"
            f"Quantity: {position.quantity:.6f} (${position.value_usd:,.2f})\n"
            f"Entry: ${analysis.price:,.2f}\n\n"
            f"{risk_summary}\n\n"
            f"Mode: *{self._executor.mode.upper()}*\n"
            f"⏰ Expires in 15 minutes"
        )

        return {"message": message, "keyboard": trade_approval_keyboard(trade_id)}

    async def execute_approved_trade(self, trade_id: str) -> str:
        """Execute a trade that was approved via Telegram button."""
        trade = self._pending_trades.pop(trade_id, None)
        if not trade:
            return "Trade expired or not found."

        if self._trading_stopped:
            return "Trading stopped. Cannot execute."

        result = await self._executor.execute(
            symbol=trade["symbol"],
            side=trade["side"],
            quantity=trade["quantity"],
            price=trade["price"],
        )

        if result.success:
            self._portfolio.add_position(trade["symbol"], trade["quantity"], trade["price"])
            self._portfolio.increment_trades_today()
            self._portfolio.update_last_trade_time()

            if self._sheets_logger:
                self._sheets_logger.log_trade(
                    trade["symbol"], trade["side"], trade["quantity"],
                    trade["price"], result.mode, result.order_id
                )

            return (
                f"✅ Trade executed!\n"
                f"Order: {result.order_id}\n"
                f"{trade['side']} {trade['quantity']:.6f} {trade['symbol']} @ ${trade['price']:,.2f}\n"
                f"Value: ${result.value_usd:,.2f}\n"
                f"Mode: {result.mode.upper()}"
            )
        return f"❌ Trade failed: {result.error}"

    def reject_trade(self, trade_id: str) -> None:
        self._pending_trades.pop(trade_id, None)

    async def _expire_trade(self, trade_id: str) -> None:
        """Auto-expire pending trade after timeout."""
        await asyncio.sleep(APPROVAL_TIMEOUT)
        if trade_id in self._pending_trades:
            self._pending_trades.pop(trade_id)
            logger.info("Trade %s expired (no approval within %ds)", trade_id, APPROVAL_TIMEOUT)
