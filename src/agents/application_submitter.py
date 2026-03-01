"""ApplicationSubmitter: fills and submits job applications via browser."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_application_submitter(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Application Submitter",
        goal=(
            "Fill out and submit job applications accurately using the browser. "
            "Upload the tailored resume and cover letter. Log the application to Google Sheets."
        ),
        backstory=(
            "You are a meticulous automation specialist who never makes errors filling forms. "
            "You always verify the submission was successful before logging it."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=int(os.getenv("MAX_AGENT_ITERATIONS", "5")),
    )
