"""
AI Agent Workspace v2.0 — Entry Point
Lazy-loads all crews on first use to minimize startup RAM.
Idle footprint: ~150MB (vs ~450MB eager-load)
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)


def get_allowed_users() -> list[int]:
    raw = os.getenv("ALLOWED_USERS", "")
    return [int(uid.strip()) for uid in raw.split(",") if uid.strip().isdigit()]


async def main() -> None:
    logger.info("Starting AI Agent Workspace v2.0")

    # ── Storage (always loaded — needed by everything) ───────────────────────
    from storage.redis_session import RedisSession
    from storage.redis_cache import RedisCache
    from storage.qdrant_rag import QdrantRAG
    from security.audit_logger import AuditLogger

    redis_session = RedisSession()
    redis_cache = RedisCache()

    if not redis_session.ping():
        logger.warning("Redis unavailable — sessions/cache disabled")
        redis_session = None
        redis_cache = None

    qdrant_rag = None
    try:
        qdrant_rag = QdrantRAG()
        logger.info("Qdrant connected")
    except Exception as exc:
        logger.warning("Qdrant unavailable: %s", exc)

    audit = AuditLogger()

    # ── Intent store (context safety layer) ─────────────────────────────────
    from storage.intent_store import IntentStore
    intent_store = IntentStore(redis_cache)

    # ── Lazy router — crews created on first use ─────────────────────────────
    from router import LazyRouter
    router = LazyRouter(
        redis_session=redis_session,
        redis_cache=redis_cache,
        qdrant_rag=qdrant_rag,
        audit_logger=audit,
        intent_store=intent_store,
    )

    # ── Telegram Bot ─────────────────────────────────────────────────────────
    from bot.telegram_bot import TelegramBot
    bot = TelegramBot(router=router)

    # ── Scheduler ────────────────────────────────────────────────────────────
    from scheduler.jobs import create_scheduler
    allowed_users = get_allowed_users()
    scheduler = create_scheduler(bot, router, allowed_users)

    try:
        await bot.start()
        scheduler.start()
        logger.info("All systems up. Allowed users: %s", allowed_users)
        await asyncio.Event().wait()

    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutdown signal received")
    finally:
        logger.info("Shutting down...")
        scheduler.shutdown(wait=False)
        await bot.stop()
        try:
            from tools.browser.browser_pool import BrowserPool
            await BrowserPool().close()
        except Exception:
            pass
        logger.info("Shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
