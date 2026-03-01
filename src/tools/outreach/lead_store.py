"""Lead storage and deduplication using Qdrant."""

import hashlib
import logging
from typing import Any

logger = logging.getLogger(__name__)


class LeadStore:
    def __init__(self, qdrant_rag=None) -> None:
        self._qdrant = qdrant_rag  # QdrantRAG instance

    def _fingerprint(self, lead: dict) -> str:
        """Unique hash for deduplication."""
        key = f"{lead.get('email', '')}{lead.get('name', '')}{lead.get('company', '')}"
        return hashlib.md5(key.encode()).hexdigest()

    def save_lead(self, lead: dict[str, Any]) -> str | None:
        """Save a lead. Returns point_id if saved, None if duplicate."""
        if not self._qdrant:
            logger.warning("QdrantRAG not available, lead not saved")
            return None

        fingerprint = self._fingerprint(lead)
        existing = self._qdrant.search(
            "leads",
            query=f"{lead.get('name', '')} {lead.get('company', '')}",
            top_k=3,
            filter_field="fingerprint",
            filter_value=fingerprint,
        )
        if existing:
            logger.debug("Duplicate lead skipped: %s at %s", lead.get("name"), lead.get("company"))
            return None

        lead["fingerprint"] = fingerprint
        lead.setdefault("status", "new")
        point_id = self._qdrant.add_lead(lead)
        logger.info("Lead saved: %s at %s", lead.get("name"), lead.get("company"))
        return point_id

    def save_leads_batch(self, leads: list[dict]) -> dict[str, int]:
        """Save multiple leads. Returns {'saved': n, 'skipped': m}."""
        saved, skipped = 0, 0
        for lead in leads:
            result = self.save_lead(lead)
            if result:
                saved += 1
            else:
                skipped += 1
        return {"saved": saved, "skipped": skipped}

    def search_leads(self, query: str, top_k: int = 10) -> list[dict]:
        """Search leads by semantic query."""
        if not self._qdrant:
            return []
        return self._qdrant.search_leads(query, top_k)

    def update_lead_status(self, point_id: str, status: str) -> None:
        """Update lead status (new/contacted/replied/converted)."""
        if not self._qdrant:
            return
        # Qdrant payload update
        try:
            self._qdrant._client.set_payload(
                collection_name="leads",
                payload={"status": status},
                points=[point_id],
            )
        except Exception as exc:
            logger.error("Failed to update lead status: %s", exc)
