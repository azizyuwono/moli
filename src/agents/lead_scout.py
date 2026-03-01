"""LeadScout: finds potential clients/leads via LinkedIn and web directories."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_lead_scout(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="B2B Lead Scout",
        goal=(
            "Find potential clients who need Flutter/mobile development services. "
            "Target: startups (Series A-B), tech companies with mobile apps, "
            "companies hiring mobile devs (= outsourcing opportunity). "
            "Collect: name, role, company, email if available."
        ),
        backstory=(
            "You are a sales development specialist who knows how to identify buying signals. "
            "A company posting mobile dev jobs = they need developers = warm lead. "
            "You build targeted lists of decision-makers, not random people."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=int(os.getenv("MAX_AGENT_ITERATIONS", "5")),
    )
