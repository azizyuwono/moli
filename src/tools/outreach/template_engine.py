"""Jinja2 template engine for personalized emails."""

import logging
from jinja2 import Environment, BaseLoader, TemplateError

logger = logging.getLogger(__name__)

# Default email templates
COLD_EMAIL_SUBJECT = "Flutter Developer Available for {{ role }} at {{ company }}"

COLD_EMAIL_BODY = """
<html><body>
<p>Hi {{ name }},</p>

<p>I came across {{ company }} and was impressed by {{ company_highlight | default("your work") }}.</p>

<p>I'm a Flutter developer with 3+ years building cross-platform mobile apps.
Some highlights:</p>
<ul>
  <li>Published apps on Play Store & App Store</li>
  <li>Strong in Dart, state management (Riverpod/Bloc), REST APIs</li>
  <li>Available for remote freelance or full-time roles</li>
</ul>

<p>Would you be open to a quick 15-minute call to explore if there's a fit?</p>

<p>Best,<br>
{{ sender_name | default("Aziz") }}<br>
{{ sender_email | default("") }}</p>
</body></html>
"""

FOLLOW_UP_BODY = """
<html><body>
<p>Hi {{ name }},</p>

<p>Just following up on my previous email about Flutter development opportunities at {{ company }}.</p>

<p>I'd love to connect if there's a fit. Happy to share my portfolio or answer any questions.</p>

<p>Best,<br>
{{ sender_name | default("Aziz") }}</p>
</body></html>
"""


class TemplateEngine:
    def __init__(self) -> None:
        self._env = Environment(loader=BaseLoader())

    def render(self, template_str: str, context: dict) -> str:
        """Render a Jinja2 template string with the given context."""
        try:
            template = self._env.from_string(template_str)
            return template.render(**context)
        except TemplateError as exc:
            logger.error("Template render error: %s", exc)
            return template_str  # return raw template on error

    def get_cold_email(self, context: dict) -> tuple[str, str]:
        """Returns (subject, body) for a cold email."""
        subject = self.render(COLD_EMAIL_SUBJECT, context)
        body = self.render(COLD_EMAIL_BODY, context)
        return subject, body

    def get_follow_up(self, context: dict) -> tuple[str, str]:
        """Returns (subject, body) for a follow-up email."""
        subject = f"Re: Flutter Developer for {context.get('company', 'your team')}"
        body = self.render(FOLLOW_UP_BODY, context)
        return subject, body
