"""GigScout: finds relevant freelance gigs on Upwork."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_gig_scout(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Freelance Gig Scout",
        goal=(
            "Find high-value freelance gigs on Upwork that match Flutter/mobile/backend development skills. "
            "Filter for: budget > $500, client has history, posted < 48h ago. Rank by fit and value."
        ),
        backstory=(
            "You are a freelance market specialist who knows exactly where to find the best gigs "
            "for developers. You're ruthless about filtering out low-quality postings — only surface "
            "gigs with real budgets and serious clients."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=int(os.getenv("MAX_AGENT_ITERATIONS", "5")),
    )
