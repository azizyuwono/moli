"""Outreach Crew: LeadScout -> OutreachWriter -> EmailSender -> FollowUpScheduler."""

import logging
import time

from crewai import Crew, Task

from agents.lead_scout import make_lead_scout
from agents.outreach_writer import make_outreach_writer
from tools.outreach.email_sender import EmailSender
from tools.outreach.lead_store import LeadStore
from tools.outreach.follow_up_scheduler import FollowUpScheduler

logger = logging.getLogger(__name__)


class OutreachCrew:
    def __init__(self, qdrant_rag=None, cache=None, sheets_logger=None) -> None:
        self._lead_store = LeadStore(qdrant_rag)
        self._email_sender = EmailSender()
        self._follow_up = FollowUpScheduler(cache)
        self._sheets_logger = sheets_logger
        self._scout = make_lead_scout()
        self._writer = make_outreach_writer()

    def find_leads(self, niche: str, count: int = 10) -> list[dict]:
        """Find and store leads for a given niche."""
        import asyncio
        from tools.browser.adapters import LinkedInAdapter

        async def _search():
            adapter = LinkedInAdapter()
            return await adapter.search_leads(niche, max_results=count)

        leads = asyncio.run(_search())
        stats = self._lead_store.save_leads_batch(leads)
        logger.info("Leads: saved=%d, skipped=%d", stats["saved"], stats["skipped"])
        return leads

    async def run_outreach(self, niche: str, daily_limit: int = 3) -> str:
        """Full outreach flow: find leads, write emails, send, schedule follow-ups."""
        leads = self.find_leads(niche, count=daily_limit * 2)
        if not leads:
            return "No leads found."

        results = []
        sent_count = 0

        for lead in leads[:daily_limit]:
            if sent_count >= daily_limit:
                break
            if not lead.get("email"):
                continue

            # Write personalized email
            scout_task = Task(
                description=f"Analyze this lead and their company for personalization:\nName: {lead.get('name')}\nRole: {lead.get('role')}\nCompany: {lead.get('company')}",
                expected_output="Key personalization hooks for cold email",
                agent=self._scout,
            )

            write_task = Task(
                description=(
                    f"Write a cold email for:\n"
                    f"Name: {lead.get('name')}\nRole: {lead.get('role')}\nCompany: {lead.get('company')}\n\n"
                    "Max 100 words. Very specific opening line. CTA: 15-min call."
                ),
                expected_output="Cold email subject and body (max 100 words)",
                agent=self._writer,
                context=[scout_task],
            )

            crew = Crew(
                agents=[self._scout, self._writer],
                tasks=[scout_task, write_task],
                verbose=False,
            )
            email_content = str(crew.kickoff())

            # Parse subject and body from output
            lines = email_content.strip().split("\n")
            subject = lines[0].replace("Subject:", "").strip() if lines else "Flutter Developer Available"
            body = "\n".join(lines[1:]).strip() if len(lines) > 1 else email_content

            result = self._email_sender.send(
                to=lead["email"],
                subject=subject,
                body=body,
                html=False,
            )

            if result.success:
                sent_count += 1
                self._follow_up.schedule(lead, initial_sent_at=time.time())
                if self._sheets_logger:
                    self._sheets_logger.log_outreach(
                        lead.get("name", ""), lead.get("company", ""),
                        lead["email"], "Sent"
                    )
                results.append(f"✅ {lead.get('name')} @ {lead.get('company')}")
            else:
                results.append(f"❌ {lead.get('name')} @ {lead.get('company')}: {result.error}")

        return f"Sent {sent_count}/{len(leads)} emails:\n" + "\n".join(results)

    def send_due_follow_ups(self) -> int:
        """Send any follow-up emails that are due. Returns count sent."""
        due = self._follow_up.get_due_tasks()
        sent = 0
        for task in due:
            if not task.recipient_email:
                continue
            step_label = f"Follow-up #{task.sequence_step}"
            subject = f"Re: Flutter Developer for {task.company}"
            body = (
                f"Hi {task.recipient_name},\n\n"
                f"Just circling back on my earlier note about Flutter development at {task.company}.\n\n"
                "Would love to connect if there's ever a fit.\n\nBest, Aziz"
            )
            result = self._email_sender.send(to=task.recipient_email, subject=subject, body=body)
            if result.success:
                self._follow_up.mark_sent(task.lead_id, task.sequence_step)
                sent += 1
        return sent
