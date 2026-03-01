"""Briefing Crew: collects data and synthesizes daily briefing."""

from crewai import Crew, Task

from agents.briefing_generator import make_briefing_generator
from tools.briefing.weather import WeatherFetcher
from tools.briefing.news import NewsFetcher
from tools.briefing.calendar_fetch import CalendarFetcher
from tools.briefing.gmail_fetch import GmailFetcher
from tools.briefing.market_summary import MarketSummary


class BriefingCrew:
    def __init__(self, market_data=None) -> None:
        self._weather = WeatherFetcher()
        self._news = NewsFetcher()
        self._calendar = CalendarFetcher()
        self._gmail = GmailFetcher()
        self._market = MarketSummary(market_data)
        self._generator = make_briefing_generator()

    def generate(self) -> str:
        """Collect all data and synthesize into a briefing."""
        # Collect raw data (no LLM cost here)
        weather_data = self._weather.get_current()
        news_articles = self._news.get_top_headlines(
            topics=["technology", "AI", "cryptocurrency", "Indonesia"], count=5
        )
        calendar_events = self._calendar.get_today_events()
        emails = self._gmail.get_unread_summary(max_count=5)
        market_prices = self._market.get_summary()

        # Format each section
        weather_text = self._weather.format(weather_data)
        news_text = self._news.format(news_articles)
        calendar_text = self._calendar.format(calendar_events)
        email_text = self._gmail.format(emails)
        market_text = self._market.format(market_prices)

        # Synthesize with LLM (one agent, one task)
        raw_data = f"""
{weather_text}

{news_text}

{calendar_text}

{email_text}

{market_text}
"""
        synthesis_task = Task(
            description=(
                f"Synthesize this morning data into a concise daily briefing:\n\n{raw_data}\n\n"
                "Format as a structured digest with sections. Highlight what needs action today. "
                "Max 400 words. Use Telegram markdown formatting."
            ),
            expected_output="Formatted daily briefing ready to send via Telegram",
            agent=self._generator,
        )

        crew = Crew(
            agents=[self._generator],
            tasks=[synthesis_task],
            verbose=False,
        )

        result = crew.kickoff()
        return str(result)
