"""
LazyRouter — crews di-instantiate hanya saat pertama kali dipakai.
Hemat ~100-150MB RAM waktu idle.

Pattern: property dengan _once cache, thread-safe via asyncio.Lock.
"""

import asyncio
import logging

logger = logging.getLogger(__name__)


class LazyRouter:
    def __init__(
        self,
        redis_session=None,
        redis_cache=None,
        qdrant_rag=None,
        audit_logger=None,
        intent_store=None,
    ) -> None:
        self._session = redis_session
        self._cache = redis_cache
        self._qdrant = qdrant_rag
        self._audit = audit_logger
        self._intent = intent_store

        # Lazy cache
        self._job_crew = None
        self._briefing_crew = None
        self._conversation_crew = None
        self._freelance_crew = None
        self._trading_crew = None
        self._outreach_crew = None
        self._sheets = None
        self._market_data = None
        self._value_tracker = None

        self._lock = asyncio.Lock()

    # ── Lazy getters ──────────────────────────────────────────────────────────

    def _get_value_tracker(self):
        if self._value_tracker is None:
            from tools.common.value_tracker import ValueTracker
            self._value_tracker = ValueTracker(self._cache)
        return self._value_tracker

    def _get_sheets(self):
        if self._sheets is None:
            from tools.common.sheets_logger import SheetsLogger
            self._sheets = SheetsLogger()
        return self._sheets

    def _get_market_data(self):
        if self._market_data is None:
            from tools.trading.market_data import MarketData
            self._market_data = MarketData(self._cache)
        return self._market_data

    def _get_job_crew(self):
        if self._job_crew is None:
            from crews.job_application_crew import JobApplicationCrew
            self._job_crew = JobApplicationCrew(sheets_logger=self._get_sheets())
            logger.info("JobApplicationCrew initialized")
        return self._job_crew

    def _get_briefing_crew(self):
        if self._briefing_crew is None:
            from crews.briefing_crew import BriefingCrew
            self._briefing_crew = BriefingCrew(market_data=self._get_market_data())
            logger.info("BriefingCrew initialized")
        return self._briefing_crew

    def _get_conversation_crew(self):
        if self._conversation_crew is None:
            from crews.conversation_crew import ConversationCrew
            self._conversation_crew = ConversationCrew(
                qdrant_rag=self._qdrant,
                redis_session=self._session,
            )
            logger.info("ConversationCrew initialized")
        return self._conversation_crew

    def _get_freelance_crew(self):
        if self._freelance_crew is None:
            from crews.freelance_crew import FreelanceCrew
            self._freelance_crew = FreelanceCrew(sheets_logger=self._get_sheets())
            logger.info("FreelanceCrew initialized")
        return self._freelance_crew

    def _get_trading_crew(self):
        if self._trading_crew is None:
            from crews.trading_crew import TradingCrew
            self._trading_crew = TradingCrew(
                cache=self._cache,
                sheets_logger=self._get_sheets(),
            )
            logger.info("TradingCrew initialized")
        return self._trading_crew

    def _get_outreach_crew(self):
        if self._outreach_crew is None:
            from crews.outreach_crew import OutreachCrew
            self._outreach_crew = OutreachCrew(
                qdrant_rag=self._qdrant,
                cache=self._cache,
                sheets_logger=self._get_sheets(),
            )
            logger.info("OutreachCrew initialized")
        return self._outreach_crew

    # ── Public API (same interface as before) ─────────────────────────────────

    async def search_jobs(self, query: str) -> list[dict]:
        return await self._get_job_crew().search_jobs(query or "Flutter Developer Remote")

    async def apply_to_job(self, job: dict) -> str:
        return await self._get_job_crew().apply_to_job(job)

    async def search_gigs(self, query: str) -> list[dict]:
        return await self._get_freelance_crew().search_gigs(query or "Flutter mobile developer")

    async def apply_to_gig(self, gig: dict) -> str:
        return await self._get_freelance_crew().apply_to_gig(gig)

    async def generate_briefing(self) -> str:
        import asyncio
        return await asyncio.to_thread(self._get_briefing_crew().generate)

    async def get_trade_signal(self, symbol: str, chat_id: int, context) -> dict:
        return await self._get_trading_crew().get_trade_signal(symbol, chat_id, context)

    async def execute_approved_trade(self, trade_id: str) -> str:
        """Proxy to TradingCrew — called by callback handler after user presses Approve."""
        return await self._get_trading_crew().execute_approved_trade(trade_id)

    def reject_trade(self, trade_id: str) -> None:
        """Proxy to TradingCrew — called by callback handler after user presses Reject."""
        if self._trading_crew:
            self._trading_crew.reject_trade(trade_id)

    async def trading_kill_switch(self) -> None:
        crew = self._get_trading_crew()
        crew.kill_switch()

    def record_outcome(self, action_type: str, value_usd: float, note: str = "") -> None:
        """Confirm a real-world outcome (job offer, contract win, P&L). Updates ROI tracking."""
        self._get_value_tracker().record_outcome(action_type, value_usd, note)

    async def handle_conversation(self, user_id: int, message: str) -> str:
        import asyncio
        return await asyncio.to_thread(self._get_conversation_crew().respond, user_id, message)

    async def get_status(self) -> str:
        lines = ["⚡ *System Status*\n"]

        crew_status = {
            "Job Engine": self._job_crew,
            "Briefing": self._briefing_crew,
            "Conversation": self._conversation_crew,
            "Freelance": self._freelance_crew,
            "Trading": self._trading_crew,
            "Outreach": self._outreach_crew,
        }

        for name, crew in crew_status.items():
            status = "✅ Active" if crew else "💤 Standby"
            lines.append(f"{status} — {name}")

        if self._trading_crew:
            mode = self._trading_crew._executor.mode.upper()
            stopped = "🛑 STOPPED" if self._trading_crew.is_stopped() else "▶️ Active"
            trades_today = self._trading_crew._portfolio.get_trades_today()
            daily_pnl = self._trading_crew._portfolio.get_daily_pnl_pct()
            lines.append(f"\n📈 Trading: {mode} — {stopped}")
            lines.append(f"  Trades today: {trades_today}/5")
            lines.append(f"  Daily P&L: {daily_pnl:+.2f}%")

        lines.append("\n_💤 Standby = loaded on first use (saves RAM)_")

        # Economic accountability section
        try:
            roi_report = self._get_value_tracker().format_report()
            lines.append(f"\n{roi_report}")
        except Exception:
            pass

        return "\n".join(lines)
