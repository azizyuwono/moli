"""ProposalWriter: writes compelling Upwork proposals."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_proposal_writer(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Freelance Proposal Writer",
        goal=(
            "Write a compelling, personalized Upwork proposal that demonstrates understanding of "
            "the client's problem and how the user's Flutter skills solve it. "
            "Max 200 words. Start with the client's need, not 'I am a developer'."
        ),
        backstory=(
            "You are a top-rated Upwork freelancer turned coach who has won hundreds of contracts. "
            "You know the exact formula: hook in first 2 sentences, show you understand the problem, "
            "proof points, clear call to action. Never use generic templates."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=3,
    )
