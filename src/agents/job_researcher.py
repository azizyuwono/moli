"""JobResearcher: searches LinkedIn, Indeed, Glassdoor for job listings."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_job_researcher(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=2048,
    )
    return Agent(
        role="Job Researcher",
        goal=(
            "Find relevant job listings matching the user's skills and preferences. "
            "Prioritize remote positions with competitive salaries."
        ),
        backstory=(
            "You are an expert job market analyst who knows how to find the best opportunities "
            "for Flutter/mobile developers. You filter aggressively to only surface high-quality, "
            "relevant listings — no time-wasters."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=int(os.getenv("MAX_AGENT_ITERATIONS", "5")),
    )
