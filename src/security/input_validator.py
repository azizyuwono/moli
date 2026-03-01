"""Input validation and sanitization for user messages."""

import os
import re
import logging

logger = logging.getLogger(__name__)

MAX_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", "2000"))

# Block shell injection patterns
_SHELL_INJECTION_RE = re.compile(
    r"[;&|`$<>]|\b(rm|sudo|chmod|chown|curl|wget|nc|ncat|bash|sh|python|eval|exec)\b",
    re.IGNORECASE,
)

# Block SQL injection patterns
_SQL_INJECTION_RE = re.compile(
    r"\b(SELECT|INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|EXEC|UNION)\b",
    re.IGNORECASE,
)


class InputValidator:
    @staticmethod
    def validate(text: str) -> tuple[bool, str]:
        """
        Returns (is_valid, error_message).
        Empty error_message means valid.
        """
        if not text or not text.strip():
            return False, "Empty message."

        if len(text) > MAX_LENGTH:
            return False, f"Message too long (max {MAX_LENGTH} chars)."

        if _SHELL_INJECTION_RE.search(text):
            logger.warning("Shell injection attempt: %r", text[:100])
            return False, "Invalid input detected."

        if _SQL_INJECTION_RE.search(text):
            logger.warning("SQL injection attempt: %r", text[:100])
            return False, "Invalid input detected."

        return True, ""

    @staticmethod
    def sanitize(text: str) -> str:
        """Strip control characters and normalize whitespace."""
        # Remove non-printable chars except newline and tab
        cleaned = re.sub(r"[^\x09\x0A\x20-\x7E\u00A0-\uFFFF]", "", text)
        return cleaned.strip()
