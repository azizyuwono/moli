"""
APScheduler cron jobs. All schedules in Asia/Jakarta timezone.
Replaces n8n — runs in-process, <10MB RAM overhead.

Schedule:
  07:00  — Daily briefing
  08:00  — Upwork gig scout
  09:00  — Job search (LinkedIn + Indeed)
  10:00  — Outreach follow-ups
  */4h   — Market data refresh + signal scan
"""

import logging
import os

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)

TIMEZONE = os.getenv("BRIEFING_TIMEZONE", "Asia/Jakarta")
BRIEFING_HOUR = int(os.getenv("BRIEFING_HOUR", "7"))
BRIEFING_MINUTE = int(os.getenv("BRIEFING_MINUTE", "0"))

JOB_KEYWORDS = os.getenv("JOB_KEYWORDS", "Flutter Developer").split(",")
GIG_KEYWORDS = os.getenv("JOB_KEYWORDS", "Flutter mobile developer").split(",")


def create_scheduler(
    bot,
    router,
    allowed_users: list[int],
) -> AsyncIOScheduler:
    """Create and configure the APScheduler instance."""
    scheduler = AsyncIOScheduler(timezone=TIMEZONE)

    async def send_briefing():
        logger.info("Running scheduled briefing")
        try:
            briefing = await router.generate_briefing()
            for user_id in allowed_users:
                try:
                    await bot.application.bot.send_message(
                        chat_id=user_id,
                        text=briefing,
                        parse_mode="Markdown",
                    )
                except Exception as exc:
                    logger.error("Failed to send briefing to %s: %s", user_id, exc)
        except Exception as exc:
            logger.error("Briefing job failed: %s", exc)

    async def run_job_search():
        logger.info("Running scheduled job search")
        try:
            for keyword in JOB_KEYWORDS[:1]:  # Search 1 keyword at a time to save RAM
                keyword = keyword.strip()
                jobs = await router.search_jobs(keyword)
                if jobs and allowed_users:
                    text = f"🔍 *Job Search: {keyword}*\nFound {len(jobs)} new listings. Use /jobs {keyword} to view."
                    for user_id in allowed_users:
                        try:
                            await bot.application.bot.send_message(
                                chat_id=user_id,
                                text=text,
                                parse_mode="Markdown",
                            )
                        except Exception as exc:
                            logger.error("Failed to send job alert to %s: %s", user_id, exc)
        except Exception as exc:
            logger.error("Job search job failed: %s", exc)

    async def run_gig_scout():
        logger.info("Running scheduled gig scout")
        try:
            for keyword in GIG_KEYWORDS[:1]:
                keyword = keyword.strip()
                gigs = await router.search_gigs(keyword)
                if gigs and allowed_users:
                    text = f"💼 *Upwork Gigs: {keyword}*\nFound {len(gigs)} gigs. Use /gigs {keyword} to view."
                    for user_id in allowed_users:
                        try:
                            await bot.application.bot.send_message(
                                chat_id=user_id,
                                text=text,
                                parse_mode="Markdown",
                            )
                        except Exception as exc:
                            logger.error("Failed to send gig alert to %s: %s", user_id, exc)
        except Exception as exc:
            logger.error("Gig scout job failed: %s", exc)

    async def run_follow_ups():
        logger.info("Running outreach follow-up sender")
        try:
            if router._outreach_crew:
                sent = router._outreach_crew.send_due_follow_ups()
                if sent:
                    logger.info("Sent %d follow-up emails", sent)
        except Exception as exc:
            logger.error("Follow-up job failed: %s", exc)

    async def run_market_scan():
        """Scan top symbols every 4h. Only sends alert if signal is BUY/SELL."""
        logger.info("Running market signal scan")
        try:
            if not router._trading_crew or router._trading_crew.is_stopped():
                return
            for symbol in ["BTC", "ETH"]:
                signal_data = await router.get_trade_signal(symbol, 0, None)
                msg = signal_data.get("message", "")
                keyboard = signal_data.get("keyboard")
                if keyboard and allowed_users:  # only send if there's a trade proposal
                    for user_id in allowed_users:
                        try:
                            await bot.application.bot.send_message(
                                chat_id=user_id,
                                text=f"📊 *Market Alert*\n{msg}",
                                parse_mode="Markdown",
                                reply_markup=keyboard,
                            )
                        except Exception as exc:
                            logger.error("Failed to send market alert to %s: %s", user_id, exc)
        except Exception as exc:
            logger.error("Market scan job failed: %s", exc)

    # Register jobs
    scheduler.add_job(
        send_briefing,
        CronTrigger(hour=BRIEFING_HOUR, minute=BRIEFING_MINUTE, timezone=TIMEZONE),
        id="briefing",
        name="Daily briefing",
        replace_existing=True,
    )

    scheduler.add_job(
        run_job_search,
        CronTrigger(hour=9, minute=0, timezone=TIMEZONE),
        id="job_search",
        name="Job search",
        replace_existing=True,
    )

    scheduler.add_job(
        run_gig_scout,
        CronTrigger(hour=8, minute=0, timezone=TIMEZONE),
        id="gig_scout",
        name="Gig scout",
        replace_existing=True,
    )

    scheduler.add_job(
        run_follow_ups,
        CronTrigger(hour=10, minute=0, timezone=TIMEZONE),
        id="follow_ups",
        name="Follow-up emails",
        replace_existing=True,
    )

    scheduler.add_job(
        run_market_scan,
        IntervalTrigger(hours=4),
        id="market_scan",
        name="Market signal scan",
        replace_existing=True,
    )

    logger.info("Scheduler configured: %d jobs registered", len(scheduler.get_jobs()))
    return scheduler
