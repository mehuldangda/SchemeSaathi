"""RAG orchestration service combining FAISS retrieval, LangChain prompts, and Gemini generation."""

from __future__ import annotations

import logging
from typing import Any, Optional

from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from app.backend.config import get_settings
from app.backend.schemas.chat import ChatAskRequest, ChatAskResponse, Citation, RetrievedChunk
from app.backend.services.retrieval_service import RetrievalService
from app.prompts.rag_prompts import build_rag_prompt

logger = logging.getLogger(__name__)

MIN_EVIDENCE_SCORE = 0.25

SCHEME_REFERENTIAL_HINTS = (
    "this scheme",
    "scheme",
    "objective",
    "about",
    "purpose",
    "eligib",
    "benefit",
    "amount",
    "income",
    "document",
    "apply",
    "deadline",
    "who can",
    "criteria",
    "age",
    "योजना",
    "पात्रता",
    "लाभ",
    "दस्तावेज",
    "आवेदन",
)


def _build_citations(chunks: list[RetrievedChunk]) -> list[Citation]:
    """Construct deduplicated Citation objects strictly from retrieved chunk metadata."""
    citations: list[Citation] = []
    seen: set[tuple] = set()
    for ch in chunks:
        key = (ch.scheme_id, ch.source_document, ch.page_number, ch.section)
        if key in seen:
            continue
        seen.add(key)
        excerpt = ch.text[:260].strip() + ("..." if len(ch.text) > 260 else "")
        citations.append(
            Citation(
                scheme_id=ch.scheme_id,
                scheme_name=ch.scheme_name,
                source_document=ch.source_document,
                source_type=ch.source_type,
                official_source_url=ch.official_source_url,
                page_number=ch.page_number,
                section=ch.section,
                document_date=ch.document_date,
                excerpt=excerpt,
            )
        )
    return citations


def _format_context_blocks(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks with explicit provenance headers for the LLM."""
    blocks: list[str] = []
    for idx, ch in enumerate(chunks, start=1):
        location = (
            f"Page {ch.page_number}"
            if ch.page_number is not None
            else f"Section: {ch.section or 'Official Webpage'}"
        )
        blocks.append(
            f"[Source {idx}]\n"
            f"Scheme: {ch.scheme_name} ({ch.scheme_id})\n"
            f"Document: {ch.source_document} ({ch.source_type})\n"
            f"Location: {location}\n"
            f"Department: {ch.department}\n"
            f"Official URL: {ch.official_source_url}\n"
            f"Text:\n{ch.text}"
        )
    return "\n\n---\n\n".join(blocks)


def _format_history(request: ChatAskRequest) -> str:
    if not request.history:
        return "None"
    lines = []
    for item in request.history[-4:]:
        role_label = "User" if item.role == "user" else "Assistant"
        lines.append(f"{role_label}: {item.content[:400]}")
    return "\n".join(lines)


class RAGService:
    """Coordinates retrieval + Gemini generation with strict evidence grounding and safe fallbacks."""

    def __init__(
        self,
        retrieval_service: Optional[RetrievalService] = None,
        llm_client: Optional[Any] = None,
    ) -> None:
        self.retrieval_service = retrieval_service or RetrievalService()
        self._injected_llm = llm_client

    def _get_llm(self, api_key: str, model_name: str) -> Any:
        if self._injected_llm is not None:
            return self._injected_llm
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            max_retries=1,
        )

    def _build_search_query(self, request: ChatAskRequest) -> str:
        """Include focused scheme name for pronoun/generic questions like 'what is this scheme for'."""
        if not request.scheme_id:
            return request.question
        q_lower = request.question.lower()
        if any(hint in q_lower for hint in SCHEME_REFERENTIAL_HINTS):
            scheme_name = self.retrieval_service.get_scheme_name(request.scheme_id)
            if scheme_name and scheme_name.lower() not in q_lower:
                return f"{scheme_name}: {request.question}"
        return request.question

    def ask(self, request: ChatAskRequest) -> ChatAskResponse:
        """Retrieve relevant official chunks and generate a grounded answer when Gemini is configured."""
        settings = get_settings()
        search_query = self._build_search_query(request)
        chunks = self.retrieval_service.search(
            query=search_query,
            top_k=request.top_k,
            scheme_id=request.scheme_id,
            government_level=request.government_level,
            min_score=0.15,
        )

        if not chunks or chunks[0].score < MIN_EVIDENCE_SCORE:
            return ChatAskResponse(
                answer=(
                    "I could not find sufficient supporting evidence in the indexed official Central and "
                    "Rajasthan government documents to answer this question reliably.\n\n"
                    "Please check the official portals directly:\n"
                    "- National Scholarship Portal: https://scholarships.gov.in/\n"
                    "- Government of India myScheme: https://www.myscheme.gov.in/\n"
                    "- Rajasthan SJE Department: https://sje.rajasthan.gov.in/"
                ),
                llm_used=False,
                llm_status="insufficient_evidence",
                model_name=None,
                citations=[],
                retrieved_chunks=chunks,
                notice="No sufficiently relevant official passages were retrieved for this query.",
            )

        citations = _build_citations(chunks)
        api_key = (settings.gemini_api_key or "").strip()

        if not api_key and self._injected_llm is None:
            return ChatAskResponse(
                answer=(
                    "Gemini API key (`GEMINI_API_KEY`) is not configured on the backend, so AI answer "
                    "synthesis is currently disabled. However, the semantic retrieval pipeline found the "
                    "relevant official document passages shown in the citations below.\n\n"
                    "To enable full AI answers, add your `GEMINI_API_KEY` to `.env` and restart the backend."
                ),
                llm_used=False,
                llm_status="gemini_not_configured",
                model_name=None,
                citations=citations,
                retrieved_chunks=chunks,
                notice="GEMINI_API_KEY not configured. Showing retrieved official evidence only.",
            )

        prompt = build_rag_prompt()
        llm = self._get_llm(api_key=api_key, model_name=settings.gemini_model)
        chain = prompt | llm | StrOutputParser()

        try:
            answer_text = chain.invoke(
                {
                    "question": request.question,
                    "history_text": _format_history(request),
                    "context_text": _format_context_blocks(chunks),
                }
            )
            return ChatAskResponse(
                answer=str(answer_text).strip(),
                llm_used=True,
                llm_status="generated",
                model_name=settings.gemini_model,
                citations=citations,
                retrieved_chunks=chunks,
                notice=None,
            )
        except Exception as exc:
            logger.warning("Gemini generation error (%s): %s", type(exc).__name__, exc)
            err_str = str(exc).lower()
            is_quota = "quota" in err_str or "429" in err_str or "rate" in err_str or "resource_exhausted" in err_str
            is_not_found = "404" in err_str or "not_found" in err_str or "no longer available" in err_str
            if is_quota:
                notice = "Gemini API rate limit or quota exceeded. Showing retrieved official document passages instead."
            elif is_not_found:
                notice = (
                    f"Configured Gemini model '{settings.gemini_model}' was not found or is deprecated. "
                    "Update GEMINI_MODEL in .env (e.g., gemini-3.5-flash-lite). Showing retrieved official passages instead."
                )
            else:
                notice = "Gemini API request failed. Showing retrieved official document passages instead."
            return ChatAskResponse(
                answer=(
                    f"{notice}\n\n"
                    "You can review the retrieved official excerpts and source links in the Citations panel below."
                ),
                llm_used=False,
                llm_status="gemini_quota_or_api_error",
                model_name=settings.gemini_model,
                citations=citations,
                retrieved_chunks=chunks,
                notice=notice,
            )
