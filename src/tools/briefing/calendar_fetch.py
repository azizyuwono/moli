"""Google Calendar fetcher via service account or OAuth."""

import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

logger = logging.getLogger(__name__)


class CalendarFetcher:
    def __init__(self) -> None:
        self._service = None
        self._calendar_id = os.getenv("GOOGLE_CALENDAR_ID", "primary")
        self._init_service()

    def _init_service(self) -> None:
        creds_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "config/service_account.json")
        token_file = os.getenv("GMAIL_TOKEN_FILE", "config/gmail_token.json")

        try:
            from googleapiclient.discovery import build

            # Try service account first
            if Path(creds_file).exists():
                from google.oauth2.service_account import Credentials
                creds = Credentials.from_service_account_file(
                    creds_file,
                    scopes=["https://www.googleapis.com/auth/calendar.readonly"],
                )
                self._service = build("calendar", "v3", credentials=creds)
                return

            # Fall back to OAuth token
            if Path(token_file).exists():
                from google.oauth2.credentials import Credentials as OAuthCreds
                from google.auth.transport.requests import Request
                import json
                with open(token_file) as f:
                    token_data = json.load(f)
                creds = OAuthCreds.from_authorized_user_info(token_data)
                if creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                self._service = build("calendar", "v3", credentials=creds)
        except Exception as exc:
            logger.warning("Google Calendar init failed: %s", exc)

    def get_today_events(self) -> list[dict]:
        """Get today's calendar events."""
        if not self._service:
            return []
        try:
            now = datetime.now(timezone.utc)
            start = now.replace(hour=0, minute=0, second=0).isoformat()
            end = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0).isoformat()

            events_result = self._service.events().list(
                calendarId=self._calendar_id,
                timeMin=start,
                timeMax=end,
                singleEvents=True,
                orderBy="startTime",
            ).execute()

            events = []
            for event in events_result.get("items", []):
                start_time = event["start"].get("dateTime", event["start"].get("date", ""))
                events.append({
                    "title": event.get("summary", "No title"),
                    "start": start_time,
                    "location": event.get("location", ""),
                })
            return events
        except Exception as exc:
            logger.error("Calendar fetch error: %s", exc)
            return []

    def format(self, events: list[dict]) -> str:
        if not events:
            return "📅 No events today"
        lines = ["📅 *Today's Events:*"]
        for event in events:
            time_str = event["start"]
            if "T" in time_str:
                dt = datetime.fromisoformat(time_str.replace("Z", "+00:00"))
                time_str = dt.strftime("%H:%M")
            lines.append(f"• {time_str} — {event['title']}")
        return "\n".join(lines)
