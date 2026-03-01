"""Telegram bot setup and initialization."""

import logging
import os

from telegram import BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from bot.handlers import (
    cmd_start,
    cmd_help,
    cmd_status,
    cmd_jobs,
    cmd_apply,
    cmd_gigs,
    cmd_briefing,
    cmd_trade,
    handle_message,
)
from bot.callback_handlers import callback_dispatcher

logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, router=None) -> None:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise ValueError("TELEGRAM_BOT_TOKEN not set")

        self._app = Application.builder().token(token).build()
        self._router = router
        self._register_handlers()

    def _register_handlers(self) -> None:
        app = self._app

        app.add_handler(CommandHandler("start", cmd_start))
        app.add_handler(CommandHandler("help", cmd_help))
        app.add_handler(CommandHandler("status", cmd_status))
        app.add_handler(CommandHandler("jobs", cmd_jobs))
        app.add_handler(CommandHandler("apply", cmd_apply))
        app.add_handler(CommandHandler("gigs", cmd_gigs))
        app.add_handler(CommandHandler("briefing", cmd_briefing))
        app.add_handler(CommandHandler("trade", cmd_trade))
        app.add_handler(CallbackQueryHandler(callback_dispatcher))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    async def set_commands(self) -> None:
        commands = [
            BotCommand("start", "Start the bot"),
            BotCommand("help", "Show help"),
            BotCommand("status", "System status"),
            BotCommand("jobs", "Search jobs"),
            BotCommand("apply", "Apply to a job"),
            BotCommand("gigs", "Search Upwork gigs"),
            BotCommand("briefing", "Get daily briefing"),
            BotCommand("trade", "Trade signals / kill switch"),
        ]
        await self._app.bot.set_my_commands(commands)

    def set_router(self, router) -> None:
        self._router = router
        self._app.bot_data["router"] = router

    async def start(self) -> None:
        await self._app.initialize()
        await self.set_commands()
        self._app.bot_data["router"] = self._router
        logger.info("Telegram bot started")
        await self._app.start()
        await self._app.updater.start_polling(drop_pending_updates=True)

    async def stop(self) -> None:
        await self._app.updater.stop()
        await self._app.stop()
        await self._app.shutdown()
        logger.info("Telegram bot stopped")

    @property
    def application(self):
        return self._app
