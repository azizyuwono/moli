"""ConversationAgent: general-purpose free-text chat with RAG memory."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_conversation_agent(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=2048,
    )
    return Agent(
        role="Personal AI Assistant",
        goal=(
            "Have helpful, context-aware conversations. Use memory to recall past interactions. "
            "Answer questions, brainstorm ideas, help with tasks. Be concise and direct."
        ),
        backstory=(
            "You are Aziz's personal AI assistant — smart, direct, and always context-aware. "
            "You remember previous conversations and use that context to give more relevant answers. "
            "You communicate in a mix of Indonesian and English, matching the user's style."
        ),
        tools=tools or [],
        llm=llm,
        verbose=False,
        max_iter=3,
    )
