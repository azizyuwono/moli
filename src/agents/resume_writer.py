"""ResumeWriter: tailors resume and cover letter for a specific job."""

import os
from crewai import Agent
from langchain_anthropic import ChatAnthropic


def make_resume_writer(tools: list | None = None) -> Agent:
    llm = ChatAnthropic(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("CLAUDE_API_KEY"),
        max_tokens=2048,
    )
    return Agent(
        role="Resume & Cover Letter Writer",
        goal=(
            "Tailor the user's resume and write a compelling cover letter for the target job. "
            "Highlight relevant Flutter/mobile experience. Keep cover letter under 250 words."
        ),
        backstory=(
            "You are an expert technical recruiter and professional writer who has helped hundreds "
            "of developers land their dream jobs. You know exactly what hiring managers look for "
            "and how to make a resume stand out without being gimmicky."
        ),
        tools=tools or [],
        llm=llm,
        verbose=bool(os.getenv("AGENT_VERBOSE", "false").lower() == "true"),
        max_iter=int(os.getenv("MAX_AGENT_ITERATIONS", "5")),
    )
