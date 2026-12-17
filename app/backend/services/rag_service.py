"""RAG orchestration service combining FAISS retrieval, LangChain prompts, and Groq generation."""

from __future__ import annotations

import logging
import re
import time
from typing import Any, Optional

import groq
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

from app.backend.config import get_settings
from app.backend.schemas.chat import ChatAskRequest, ChatAskResponse, Citation, RetrievedChunk
from app.backend.services.retrieval_service import RetrievalService
from app.prompts.rag_prompts import build_rag_prompt

logger = logging.getLogger(__name__)

MIN_EVIDENCE_SCORE = 0.25
MAX_TRANSIENT_RETRIES = 2
MAX_RETRY_BACKOFF_SECONDS = 3.0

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
            else f"Section: {ch.section or 'Official Document'}"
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


def _extract_status_code(exc: Exception) -> Optional[int]:
    status_code = getattr(exc, "status_code", None)
    if isinstance(status_code, int):
        return status_code
    response = getattr(exc, "response", None)
    if response is not None:
        code = getattr(response, "status_code", None)
        if isinstance(code, int):
            return code
    return None


def _extract_retry_after_seconds(exc: Exception) -> Optional[float]:
    response = getattr(exc, "response", None)
    if response is None:
        return None
    headers = getattr(response, "headers", None)
    if not headers:
        return None
    raw = headers.get("retry-after") or headers.get("Retry-After")
    if not raw:
        return None
    try:
        return max(0.0, float(raw))
    except (TypeError, ValueError):
        return None


def _is_transient_groq_error(exc: Exception) -> bool:
    """Retry only transient 429, 5xx, timeout, and network transport errors."""
    if isinstance(exc, (groq.RateLimitError, groq.InternalServerError, groq.APITimeoutError, groq.APIConnectionError)):
        return True
    if isinstance(exc, TimeoutError):
        return True
    status = _extract_status_code(exc)
    if status in (429, 500, 502, 503, 504):
        return True
    msg = str(exc).lower()
    return any(tok in msg for tok in ("429", "rate limit", "timed out", "timeout", "502", "503", "504"))


def _classify_groq_error(exc: Exception, model_name: str) -> tuple[str, Optional[int], str]:
    """Map Groq / transport exceptions into distinct, non-misleading user statuses."""
    status = _extract_status_code(exc)
    msg = str(exc).lower()

    if isinstance(exc, groq.RateLimitError) or status == 429 or "rate_limit" in msg or "429" in msg:
        return (
            "groq_rate_limit",
            status or 429,
            "Groq API rate limit reached (HTTP 429). Showing retrieved official PDF passages instead.",
        )

    if isinstance(exc, (groq.AuthenticationError, groq.PermissionDeniedError)) or status in (401, 403):
        return (
            "groq_auth_error",
            status or 401,
            "Groq API authentication failed (HTTP 401/403). Check GROQ_API_KEY on the backend. "
            "Showing retrieved official PDF passages instead.",
        )

    if isinstance(exc, groq.NotFoundError) or status == 404 or "model_not_found" in msg:
        return (
            "groq_model_not_found",
            status or 404,
            f"Configured Groq model '{model_name}' was not found or is unavailable (HTTP 404). "
            "Verify GROQ_MODEL in .env. Showing retrieved official PDF passages instead.",
        )

    if status == 413 or "413" in msg or "payload too large" in msg or "request entity too large" in msg:
        return (
            "groq_payload_too_large",
            413,
            "Retrieved prompt context exceeded Groq request limits (HTTP 413). "
            "Try filtering by a specific scheme. Showing retrieved official passages instead.",
        )

    if isinstance(exc, groq.BadRequestError) or status == 400:
        return (
            "groq_bad_request",
            status or 400,
            "Groq API rejected the request parameters (HTTP 400). Showing retrieved official PDF passages instead.",
        )

    if isinstance(exc, (groq.APITimeoutError, TimeoutError)) or "timeout" in msg or "timed out" in msg:
        return (
            "groq_timeout",
            status,
            "Groq API request timed out before completing generation. Showing retrieved official PDF passages instead.",
        )

    return (
        "groq_upstream_error",
        status,
        "Groq API upstream error or connection failure. Showing retrieved official PDF passages instead.",
    )


class RAGService:
    """Coordinates FAISS retrieval + Groq generation with evidence gating and bounded retries."""

    def __init__(
        self,
        retrieval_service: Optional[RetrievalService] = None,
        llm_client: Optional[Any] = None,
        sleep_fn: Optional[Any] = None,
    ) -> None:
        self.retrieval_service = retrieval_service or RetrievalService()
        self._injected_llm = llm_client
        self._sleep = sleep_fn or time.sleep
        self._cached_clients: dict[tuple[str, str], ChatGroq] = {}

    def _get_llm(self, api_key: str, model_name: str, timeout: float, max_tokens: int, temperature: float) -> Any:
        if self._injected_llm is not None:
            return self._injected_llm
        cache_key = (api_key, model_name)
        if cache_key not in self._cached_clients:
            # max_retries=0 prevents duplicate SDK retries inside our bounded retry loop.
            self._cached_clients[cache_key] = ChatGroq(
                model=model_name,
                api_key=api_key,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
                max_retries=0,
            )
        return self._cached_clients[cache_key]

    def _invoke_with_bounded_retry(self, chain: Any, payload: dict[str, Any]) -> str:
        last_exc: Optional[Exception] = None
        for attempt in range(MAX_TRANSIENT_RETRIES + 1):
            try:
                result = chain.invoke(payload)
                cleaned = re.sub(r"<br\s*/?>", "; ", str(result), flags=re.IGNORECASE)
                return cleaned.strip()
            except Exception as exc:
                last_exc = exc
                if attempt >= MAX_TRANSIENT_RETRIES or not _is_transient_groq_error(exc):
                    raise
                retry_after = _extract_retry_after_seconds(exc)
                backoff = 0.75 * (2**attempt)
                wait_seconds = min(retry_after if retry_after is not None else backoff, MAX_RETRY_BACKOFF_SECONDS)
                logger.info("Transient Groq error (attempt %d); retrying in %.2fs", attempt + 1, wait_seconds)
                if wait_seconds > 0:
                    self._sleep(wait_seconds)
        assert last_exc is not None
        raise last_exc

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
        """Retrieve relevant official chunks and generate a grounded answer when Groq is configured."""
        t0 = time.perf_counter()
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
                latency_ms=round((time.perf_counter() - t0) * 1000, 1),
                citations=[],
                retrieved_chunks=chunks,
                notice="No sufficiently relevant official passages were retrieved for this query.",
            )

        citations = _build_citations(chunks)
        api_key = (settings.groq_api_key or "").strip()

        if not api_key and self._injected_llm is None:
            return ChatAskResponse(
                answer=(
                    "Groq API key (`GROQ_API_KEY`) is not configured on the backend, so AI answer "
                    "synthesis is currently paused. However, the semantic retrieval pipeline found the "
                    "relevant official PDF passages shown in the Citations panel below.\n\n"
                    "To enable Groq-powered answers, add `GROQ_API_KEY` to `.env` (or backend secrets) and restart the backend."
                ),
                llm_used=False,
                llm_status="groq_not_configured",
                model_name=None,
                latency_ms=round((time.perf_counter() - t0) * 1000, 1),
                citations=citations,
                retrieved_chunks=chunks,
                notice="GROQ_API_KEY not configured. Showing retrieved official evidence only.",
            )

        prompt = build_rag_prompt()
        llm = self._get_llm(
            api_key=api_key,
            model_name=settings.groq_model,
            timeout=settings.groq_timeout_seconds,
            max_tokens=settings.groq_max_tokens,
            temperature=settings.groq_temperature,
        )
        chain = prompt | llm | StrOutputParser()
        invoke_payload = {
            "question": request.question,
            "history_text": _format_history(request),
            "context_text": _format_context_blocks(chunks),
        }

        try:
            answer_text = self._invoke_with_bounded_retry(chain, invoke_payload)
            return ChatAskResponse(
                answer=answer_text,
                llm_used=True,
                llm_status="generated",
                model_name=settings.groq_model,
                latency_ms=round((time.perf_counter() - t0) * 1000, 1),
                citations=citations,
                retrieved_chunks=chunks,
                notice=None,
            )
        except Exception as exc:
            logger.warning("Groq generation error (%s): %s", type(exc).__name__, exc)
            status_label, err_code, notice = _classify_groq_error(exc, settings.groq_model)
            return ChatAskResponse(
                answer=(
                    f"{notice}\n\n"
                    "You can review the retrieved official PDF excerpts and source links in the Citations panel below."
                ),
                llm_used=False,
                llm_status=status_label,  # type: ignore[arg-type]
                model_name=settings.groq_model,
                error_code=err_code,
                latency_ms=round((time.perf_counter() - t0) * 1000, 1),
                citations=citations,
                retrieved_chunks=chunks,
                notice=notice,
            )
