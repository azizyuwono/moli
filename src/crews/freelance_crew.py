"""Freelance Crew: GigScout -> ProposalWriter -> UpworkAdapter submission."""

from crewai import Crew, Task

from agents.gig_scout import make_gig_scout
from agents.proposal_writer import make_proposal_writer


class FreelanceCrew:
    def __init__(self, sheets_logger=None) -> None:
        self._sheets_logger = sheets_logger
        self._scout = make_gig_scout()
        self._writer = make_proposal_writer()

    async def search_gigs(self, query: str) -> list[dict]:
        """Search Upwork for gigs matching the query."""
        from tools.browser.adapters import UpworkAdapter

        adapter = UpworkAdapter()
        try:
            return await adapter.search(query)
        except Exception:
            return []

    async def apply_to_gig(self, gig: dict) -> str:
        """Write a proposal and submit it."""
        import asyncio

        title = gig.get("title", "")
        description = gig.get("description", "")
        gig_url = gig.get("url", "")

        scout_task = Task(
            description=f"Analyze this Upwork gig and extract the client's key requirements:\nTitle: {title}\nDescription: {description}",
            expected_output="Key requirements, tech stack needed, client type, project complexity",
            agent=self._scout,
        )

        proposal_task = Task(
            description=(
                f"Write a winning Upwork proposal for this gig:\n"
                f"Title: {title}\nDescription: {description}\n\n"
                "Max 200 words. Start with client's specific need. "
                "Show relevant Flutter/mobile experience. End with CTA for a call."
            ),
            expected_output="Proposal text ready for submission (max 200 words)",
            agent=self._writer,
            context=[scout_task],
        )

        crew = Crew(
            agents=[self._scout, self._writer],
            tasks=[scout_task, proposal_task],
            verbose=False,
        )

        result = await asyncio.to_thread(crew.kickoff)
        proposal_text = str(result)

        # Submit via browser adapter
        from tools.browser.adapters import UpworkAdapter
        import os
        adapter = UpworkAdapter()
        submitted = await adapter.submit_proposal(
            gig_url,
            proposal_text,
            bid_amount=None,  # let user set their own bid
        )

        if self._sheets_logger and submitted:
            self._sheets_logger.log_gig_proposal(title, "Upwork", gig_url, "Submitted")

        status = "✅ Submitted" if submitted else "⚠️ Manual submission needed"
        return f"{status}\n\n*Proposal:*\n{proposal_text}"
