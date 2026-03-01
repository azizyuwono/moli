"""Gmail inbox fetcher for unread summary."""

import logging
import os
from base64 import urlsafe_b64decode
from pathlib import Path

logger = logging.getLogger(__name__)


class GmailFetcher:
    def __init__(self) -> None:
        self._service = None
        self._init_service()

    def _init_service(self) -> None:
        token_file = os.getenv("GMAIL_TOKEN_FILE", "config/gmail_token.json")
        if not Path(token_file).exists():
            logger.warning("Gmail token file not found: %s", token_file)
            return
        try:
            import json
            from google.oauth2.credentials import Credentials
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build

            with open(token_file) as f:
                token_data = json.load(f)
            creds = Credentials.from_authorized_user_info(token_data)
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
            self._service = build("gmail", "v1", credentials=creds)
        except Exception as exc:
            logger.warning("Gmail init failed: %s", exc)

    def get_unread_summary(self, max_count: int = 5) -> list[dict]:
        """Get unread emails summary."""
        if not self._service:
            return []
        try:
            result = self._service.users().messages().list(
                userId="me",
                q="is:unread",
                maxResults=max_count,
            ).execute()

            messages = result.get("messages", [])
            emails = []
            for msg in messages:
                msg_data = self._service.users().messages().get(
                    userId="me",
                    id=msg["id"],
                    format="metadata",
                    metadataHeaders=["Subject", "From"],
                ).execute()
                headers = {h["name"]: h["value"] for h in msg_data.get("payload", {}).get("headers", [])}
                emails.append({
                    "subject": headers.get("Subject", "(no subject)"),
                    "from": headers.get("From", "unknown"),
                    "snippet": msg_data.get("snippet", "")[:100],
                })
            return emails
        except Exception as exc:
            logger.error("Gmail fetch error: %s", exc)
            return []

    def format(self, emails: list[dict]) -> str:
        if not emails:
            return "📧 No unread emails"
        lines = [f"📧 *{len(emails)} Unread Emails:*"]
        for email in emails:
            sender = email["from"].split("<")[0].strip().strip('"')
            lines.append(f"• *{sender}*: {email['subject'][:50]}")
        return "\n".join(lines)
