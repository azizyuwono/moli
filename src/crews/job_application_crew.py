"""Job Application Crew: JobResearcher -> ResumeWriter -> ApplicationSubmitter."""

import os
from crewai import Crew, Task

from agents.job_researcher import make_job_researcher
from agents.resume_writer import make_resume_writer
from agents.application_submitter import make_application_submitter


class JobApplicationCrew:
    def __init__(self, browser_pool=None, sheets_logger=None) -> None:
        self._browser_pool = browser_pool
        self._sheets_logger = sheets_logger

        self._researcher = make_job_researcher()
        self._writer = make_resume_writer()
        self._submitter = make_application_submitter()

    async def search_jobs(self, query: str, location: str = "Remote") -> list[dict]:
        """Search for jobs asynchronously (for quick listing)."""
        from tools.browser.adapters import LinkedInAdapter, IndeedAdapter

        results = []
        for adapter_cls in [LinkedInAdapter, IndeedAdapter]:
            adapter = adapter_cls()
            try:
                jobs = await adapter.search(query, location=location)
                results.extend(jobs)
            except Exception:
                pass
        return results[:10]

    async def apply_to_job(self, job: dict) -> str:
        """Full application flow: write materials + submit."""
        import asyncio

        job_title = job.get("title", "")
        company = job.get("company", "")
        job_url = job.get("url", "")

        research_task = Task(
            description=f"Research this job posting and company: {job_title} at {company}. URL: {job_url}. Extract key requirements and culture signals.",
            expected_output="Job requirements, company culture, key skills to highlight",
            agent=self._researcher,
        )

        write_task = Task(
            description=f"Write a tailored cover letter for {job_title} at {company}. Max 250 words. Highlight Flutter/mobile experience.",
            expected_output="Cover letter text ready for submission",
            agent=self._writer,
            context=[research_task],
        )

        submit_task = Task(
            description=f"Submit the application to {job_url} using the browser. Upload resume, paste cover letter. Log to Google Sheets.",
            expected_output="Confirmation of submission with order ID or screenshot",
            agent=self._submitter,
            context=[research_task, write_task],
        )

        crew = Crew(
            agents=[self._researcher, self._writer, self._submitter],
            tasks=[research_task, write_task, submit_task],
            verbose=False,
        )

        result = await asyncio.to_thread(crew.kickoff)

        if self._sheets_logger:
            self._sheets_logger.log_job_application(job_title, company, job_url)

        return f"✅ Applied to *{job_title}* @ {company}\n\n{result}"
