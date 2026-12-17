"""FAISS vector retrieval service with metadata filtering and persistent chunk store."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

import faiss

from app.backend.config import get_settings
from app.backend.schemas.chat import RetrievedChunk
from app.ingestion.embeddings import EmbeddingModel, get_embedding_model

logger = logging.getLogger(__name__)


class RetrievalService:
    """Handles loading the FAISS index + chunk metadata and performing filtered similarity search."""

    def __init__(
        self,
        vector_store_dir: Optional[Path] = None,
        embedding_model_name: Optional[str] = None,
    ) -> None:
        settings = get_settings()
        self.vector_store_dir = settings.resolve_path(vector_store_dir or settings.vector_store_dir)
        self.embedding_model_name = embedding_model_name or settings.embedding_model
        self._index: Optional[faiss.Index] = None
        self._chunks: list[dict] = []
        self._embedder: Optional[EmbeddingModel] = None

    def load(self, force_reload: bool = False) -> bool:
        """Load FAISS index and chunk metadata JSON from disk if available."""
        if self._index is not None and not force_reload:
            return True

        faiss_path = self.vector_store_dir / "index.faiss"
        chunks_path = self.vector_store_dir / "chunks_metadata.json"
        if not faiss_path.exists() or not chunks_path.exists():
            logger.warning("Vector store files not found in %s", self.vector_store_dir)
            self._index = None
            self._chunks = []
            return False

        self._index = faiss.read_index(str(faiss_path))
        self._chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
        return True

    @property
    def is_ready(self) -> bool:
        return self._index is not None and len(self._chunks) > 0

    @property
    def total_chunks(self) -> int:
        return len(self._chunks)

    def _get_embedder(self) -> EmbeddingModel:
        if self._embedder is None:
            self._embedder = get_embedding_model(self.embedding_model_name)
        return self._embedder

    def get_scheme_name(self, scheme_id: str) -> Optional[str]:
        """Return display name for a scheme_id from loaded chunk metadata if present."""
        if not self.load():
            return None
        for ch in self._chunks:
            if ch.get("scheme_id") == scheme_id:
                return ch.get("scheme_name")
        return None

    def search(
        self,
        query: str,
        top_k: int = 5,
        scheme_id: Optional[str] = None,
        government_level: Optional[str] = None,
        min_score: float = 0.15,
    ) -> list[RetrievedChunk]:
        """Retrieve top-k relevant chunks with optional scheme_id or government_level filtering."""
        if not self.load():
            return []

        assert self._index is not None
        query_vec = self._get_embedder().embed_query(query)
        total = len(self._chunks)
        # When metadata filters are active, scan all indexed vectors so matching
        # scheme chunks are never missed by an unfiltered top-N cutoff.
        candidate_k = total if (scheme_id or government_level) else min(total, top_k)

        scores, indices = self._index.search(query_vec, candidate_k)
        results: list[RetrievedChunk] = []

        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= total:
                continue
            if float(score) < min_score:
                continue
            chunk = self._chunks[idx]
            if scheme_id and chunk.get("scheme_id") != scheme_id:
                continue
            if government_level and chunk.get("government_level") != government_level:
                continue

            results.append(
                RetrievedChunk(
                    chunk_id=chunk["chunk_id"],
                    text=chunk["text"],
                    score=round(float(score), 4),
                    scheme_id=chunk["scheme_id"],
                    scheme_name=chunk["scheme_name"],
                    source_document=chunk["source_document"],
                    source_type=chunk["source_type"],
                    official_source_url=chunk["official_source_url"],
                    page_number=chunk.get("page_number"),
                    section=chunk.get("section"),
                    department=chunk["department"],
                    state=chunk["state"],
                    document_date=chunk.get("document_date"),
                )
            )
            if len(results) >= top_k:
                break

        return results
