"""Pydantic schemas for RAG retrieval and Ask SchemeSaathi chat."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    """A single retrieved document chunk with verified provenance metadata."""

    chunk_id: str
    text: str
    score: float
    scheme_id: str
    scheme_name: str
    source_document: str
    source_type: str
    official_source_url: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    department: str
    state: str
    document_date: Optional[str] = None


class Citation(BaseModel):
    """Structured citation grounded directly in retrieved chunk metadata."""

    scheme_id: str
    scheme_name: str
    source_document: str
    source_type: str
    official_source_url: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    document_date: Optional[str] = None
    excerpt: str


class ChatMessageItem(BaseModel):
    """Prior turn in a conversation (non-PII text only)."""

    role: Literal["user", "assistant"]
    content: str


class ChatAskRequest(BaseModel):
    """Request payload for Ask SchemeSaathi RAG assistant."""

    question: str = Field(..., min_length=2, max_length=1500)
    scheme_id: Optional[str] = None
    government_level: Optional[Literal["Central", "State"]] = None
    top_k: int = Field(default=5, ge=1, le=10)
    history: list[ChatMessageItem] = Field(default_factory=list, max_length=6)


class ChatAskResponse(BaseModel):
    """Response payload from Ask SchemeSaathi with genuine citations and typed LLM status."""

    answer: str
    llm_used: bool
    llm_status: Literal[
        "generated",
        "groq_not_configured",
        "groq_rate_limit",
        "groq_auth_error",
        "groq_model_not_found",
        "groq_bad_request",
        "groq_payload_too_large",
        "groq_timeout",
        "groq_upstream_error",
        "insufficient_evidence",
    ]
    model_name: Optional[str] = None
    error_code: Optional[int] = None
    latency_ms: Optional[float] = None
    citations: list[Citation] = Field(default_factory=list)
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    notice: Optional[str] = None
