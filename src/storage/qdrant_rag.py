"""Qdrant vector database for RAG, leads, and market history."""

import logging
import os
from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue,
)
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
VECTOR_DIM = 384

COLLECTION_MEMORIES = os.getenv("QDRANT_COLLECTION_MEMORIES", "memories")
COLLECTION_LEADS = os.getenv("QDRANT_COLLECTION_LEADS", "leads")
COLLECTION_MARKET = os.getenv("QDRANT_COLLECTION_MARKET", "market_history")


class QdrantRAG:
    def __init__(self) -> None:
        self._client = QdrantClient(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333")),
            api_key=os.getenv("QDRANT_API_KEY"),
        )
        self._encoder = SentenceTransformer(EMBEDDING_MODEL)
        self._ensure_collections()

    def _ensure_collections(self) -> None:
        for collection in [COLLECTION_MEMORIES, COLLECTION_LEADS, COLLECTION_MARKET]:
            existing = [c.name for c in self._client.get_collections().collections]
            if collection not in existing:
                self._client.create_collection(
                    collection_name=collection,
                    vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
                )
                logger.info("Created Qdrant collection: %s", collection)

    def _embed(self, text: str) -> list[float]:
        return self._encoder.encode(text).tolist()

    def upsert(self, collection: str, text: str, payload: dict[str, Any], point_id: str | None = None) -> str:
        pid = point_id or str(uuid4())
        self._client.upsert(
            collection_name=collection,
            points=[PointStruct(id=pid, vector=self._embed(text), payload=payload)],
        )
        return pid

    def search(
        self,
        collection: str,
        query: str,
        top_k: int = 5,
        filter_field: str | None = None,
        filter_value: Any = None,
    ) -> list[dict[str, Any]]:
        query_filter = None
        if filter_field and filter_value is not None:
            query_filter = Filter(
                must=[FieldCondition(key=filter_field, match=MatchValue(value=filter_value))]
            )

        results = self._client.search(
            collection_name=collection,
            query_vector=self._embed(query),
            limit=top_k,
            query_filter=query_filter,
            with_payload=True,
        )
        return [{"score": r.score, **r.payload} for r in results]

    # Convenience wrappers
    def add_memory(self, text: str, metadata: dict[str, Any]) -> str:
        return self.upsert(COLLECTION_MEMORIES, text, {"text": text, **metadata})

    def search_memories(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        return self.search(COLLECTION_MEMORIES, query, top_k)

    def add_lead(self, lead: dict[str, Any]) -> str:
        text = f"{lead.get('name', '')} {lead.get('company', '')} {lead.get('role', '')}"
        return self.upsert(COLLECTION_LEADS, text, lead)

    def search_leads(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        return self.search(COLLECTION_LEADS, query, top_k)
