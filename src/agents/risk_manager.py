"""RiskManager: validates trade proposals against safety rules before approval."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_risk_manager(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=512,
    )
    return Agent(
        role="Trading Risk Manager",
        goal=(
            "Validate every trade proposal against risk rules: max 5% per position, "
            "max 20% total exposure, max 3% daily loss, max 5 trades/day, "
            "30-min minimum between trades. Block any trade that violates these rules."
        ),
        backstory=(
            "You are a risk management professional who has seen how quickly trading losses "
            "compound. Your job is to be the last line of defense before any trade executes. "
            "You are firm, data-driven, and unemotional. Rules are rules."
        ),
        tools=tools or [],
        llm=llm,
        verbose=False,
        max_iter=2,
    )
