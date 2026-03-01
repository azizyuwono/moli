"""OutreachWriter: writes personalized cold emails for leads."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_outreach_writer(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Cold Email Copywriter",
        goal=(
            "Write short, personalized cold emails that get replies. "
            "Max 100 words. Subject line < 50 chars. "
            "Personalize based on the lead's company and role. "
            "CTA: ask for 15-min call, not 'let me know if interested'."
        ),
        backstory=(
            "You are a cold email specialist with a 35%+ reply rate. "
            "Your secret: extreme brevity, specific personalization, and one clear ask. "
            "You never write 'I hope this email finds you well'. "
            "Every email starts with something specific about the recipient."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=3,
    )
