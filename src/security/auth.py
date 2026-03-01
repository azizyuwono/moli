"""Authentication middleware - validates Telegram user against allowlist."""

import os
import logging
from functools import wraps
from typing import Callable

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


def _get_allowed_users() -> set[int]:
    raw = os.getenv("ALLOWED_USERS", "")
    return {int(uid.strip()) for uid in raw.split(",") if uid.strip().isdigit()}


class AuthMiddleware:
    def __init__(self) -> None:
        self._allowed = _get_allowed_users()
        if not self._allowed:
            logger.warning("ALLOWED_USERS is empty — all users will be rejected!")

    def is_allowed(self, user_id: int) -> bool:
        return user_id in self._allowed

    def require_auth(self, func: Callable) -> Callable:
        """Decorator for telegram handler functions."""

        @wraps(func)
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
            user = update.effective_user
            if user is None or not self.is_allowed(user.id):
                uid = user.id if user else "unknown"
                logger.warning("Unauthorized access attempt from user_id=%s", uid)
                if update.message:
                    await update.message.reply_text("⛔ Access denied.")
                return
            return await func(update, context)

        return wrapper
