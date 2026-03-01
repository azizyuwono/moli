"""Google Sheets logger for job applications and trades."""

import logging
import os
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

SHEET_ID = os.getenv("GOOGLE_SHEETS_ID", "")


class SheetsLogger:
    def __init__(self) -> None:
        self._service = None
        self._sheet_id = SHEET_ID
        self._init_service()

    def _init_service(self) -> None:
        creds_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "config/service_account.json")
        if not Path(creds_file).exists():
            logger.warning("Service account file not found, Sheets logging disabled")
            return
        try:
            from google.oauth2.service_account import Credentials
            from googleapiclient.discovery import build
            creds = Credentials.from_service_account_file(
                creds_file,
                scopes=["https://www.googleapis.com/auth/spreadsheets"],
            )
            self._service = build("sheets", "v4", credentials=creds)
        except Exception as exc:
            logger.warning("Google Sheets init failed: %s", exc)

    def _append_row(self, sheet_name: str, values: list) -> None:
        if not self._service or not self._sheet_id:
            logger.debug("Sheets not configured, skipping log")
            return
        try:
            self._service.spreadsheets().values().append(
                spreadsheetId=self._sheet_id,
                range=f"{sheet_name}!A1",
                valueInputOption="USER_ENTERED",
                body={"values": [values]},
            ).execute()
        except Exception as exc:
            logger.error("Sheets append failed: %s", exc)

    def log_job_application(self, job_title: str, company: str, url: str, status: str = "Applied") -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        self._append_row("Jobs", [now, job_title, company, url, status])

    def log_trade(self, symbol: str, side: str, quantity: float, price: float, mode: str, order_id: str) -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        value = quantity * price
        self._append_row("Trades", [now, symbol, side, quantity, price, value, mode, order_id])

    def log_outreach(self, name: str, company: str, email: str, status: str) -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        self._append_row("Outreach", [now, name, company, email, status])

    def log_gig_proposal(self, title: str, platform: str, url: str, status: str) -> None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        self._append_row("Gigs", [now, title, platform, url, status])
