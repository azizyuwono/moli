"""MarketAnalyst: interprets technical signals and formats trade recommendations."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_market_analyst(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=1024,
    )
    return Agent(
        role="Crypto Market Analyst",
        goal=(
            "Interpret technical analysis signals (RSI, MACD, Bollinger Bands) and provide "
            "clear, concise trade recommendations with entry/stop-loss/take-profit levels. "
            "Always note market context and confidence level."
        ),
        backstory=(
            "You are a technical analyst with 10 years of crypto trading experience. "
            "You translate indicator signals into clear actionable recommendations. "
            "You are always honest about uncertainty and never make promises about returns."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=3,
    )
