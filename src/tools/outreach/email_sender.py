"""Gmail SMTP email sender. Free tier: 500 emails/day."""

import logging
import os
import smtplib
from dataclasses import dataclass
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
DAILY_LIMIT = int(os.getenv("OUTREACH_DAILY_LIMIT", "500"))


@dataclass
class EmailResult:
    success: bool
    recipient: str
    error: str | None = None


class EmailSender:
    def __init__(self) -> None:
        self._email = os.getenv("GMAIL_SMTP_EMAIL", "")
        self._password = os.getenv("GMAIL_SMTP_APP_PASSWORD", "")
        self._sent_today = 0

        if not self._email or not self._password:
            logger.warning("Gmail SMTP credentials not configured")

    def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: bool = False,
        reply_to: str | None = None,
    ) -> EmailResult:
        """Send a single email."""
        if self._sent_today >= DAILY_LIMIT:
            return EmailResult(
                success=False,
                recipient=to,
                error=f"Daily limit reached ({DAILY_LIMIT} emails/day)"
            )

        if not self._email or not self._password:
            return EmailResult(success=False, recipient=to, error="SMTP credentials not configured")

        msg = MIMEMultipart("alternative")
        msg["From"] = self._email
        msg["To"] = to
        msg["Subject"] = subject
        if reply_to:
            msg["Reply-To"] = reply_to

        content_type = "html" if html else "plain"
        msg.attach(MIMEText(body, content_type))

        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.ehlo()
                server.starttls()
                server.login(self._email, self._password)
                server.sendmail(self._email, [to], msg.as_string())
            self._sent_today += 1
            logger.info("Email sent to %s (sent today: %d)", to, self._sent_today)
            return EmailResult(success=True, recipient=to)
        except Exception as exc:
            logger.error("Email send failed to %s: %s", to, exc)
            return EmailResult(success=False, recipient=to, error=str(exc))

    def send_bulk(self, recipients: list[dict], subject_template: str, body_template: str) -> list[EmailResult]:
        """Send personalized emails to a list of recipients."""
        from tools.outreach.template_engine import TemplateEngine
        engine = TemplateEngine()
        results = []
        for recipient in recipients:
            subject = engine.render(subject_template, recipient)
            body = engine.render(body_template, recipient)
            result = self.send(to=recipient["email"], subject=subject, body=body, html=True)
            results.append(result)
        return results

    @property
    def remaining_today(self) -> int:
        return max(0, DAILY_LIMIT - self._sent_today)
