"""Structured audit log for all agent actions and Telegram commands."""

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

LOG_DIR = Path(os.getenv("LOG_DIR", "logs"))


class AuditLogger:
    def __init__(self) -> None:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self._log_file = LOG_DIR / "audit.jsonl"

    def log(
        self,
        event_type: str,
        user_id: int,
        details: dict,
        outcome: str = "success",
    ) -> None:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event_type,
            "user_id": user_id,
            "outcome": outcome,
            **details,
        }
        try:
            with self._log_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError as exc:
            logger.error("Failed to write audit log: %s", exc)

    def log_command(self, user_id: int, command: str, args: str = "") -> None:
        self.log("command", user_id, {"command": command, "args": args})

    def log_trade(self, user_id: int, action: str, symbol: str, qty: float, price: float) -> None:
        self.log(
            "trade",
            user_id,
            {"action": action, "symbol": symbol, "qty": qty, "price": price},
        )

    def log_job_application(self, user_id: int, job_title: str, company: str, url: str) -> None:
        self.log(
            "job_application",
            user_id,
            {"job_title": job_title, "company": company, "url": url},
        )

    def log_email_sent(self, user_id: int, recipient: str, subject: str) -> None:
        self.log("email_sent", user_id, {"recipient": recipient, "subject": subject})

    def log_error(self, user_id: int, error: str, context: dict | None = None) -> None:
        self.log("error", user_id, {"error": error, **(context or {})}, outcome="error")
