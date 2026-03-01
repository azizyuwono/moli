"""BriefingGenerator: synthesizes weather, news, calendar, email, market into daily digest."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_briefing_generator(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Daily Briefing Generator",
        goal=(
            "Synthesize weather, top news, today's calendar events, unread emails, and market prices "
            "into a concise, actionable morning briefing under 400 words. Prioritize what matters most."
        ),
        backstory=(
            "You are a personal executive assistant who prepares crisp morning briefings. "
            "You know how to distill complex information into clear, prioritized summaries "
            "that help the user plan their day effectively."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=3,
    )
