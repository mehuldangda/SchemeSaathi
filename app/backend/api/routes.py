"""FastAPI REST API routes for SchemeSaathi."""

from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.backend.config import get_settings
from app.backend.schemas.chat import ChatAskRequest, ChatAskResponse, RetrievedChunk
from app.backend.schemas.profile import (
    DiscoveryRequest,
    DiscoveryResponse,
    EligibilityEvaluateRequest,
    EligibilityEvaluateResponse,
    SchemeCheckRequest,
    SchemeCheckResponse,
)
from app.backend.schemas.scheme import (
    SchemeComparisonRequest,
    SchemeComparisonResponse,
    SchemeDetail,
    SchemeSummary,
)
from app.backend.services.discovery_service import check_single_scheme, discover_schemes
from app.backend.services.eligibility_engine import evaluate_all_schemes
from app.backend.services.rag_service import RAGService
from app.backend.services.retrieval_service import RetrievalService
from app.backend.services.scheme_service import SchemeService

router = APIRouter()

_scheme_service: Optional[SchemeService] = None
_retrieval_service: Optional[RetrievalService] = None
_rag_service: Optional[RAGService] = None


def get_scheme_service() -> SchemeService:
    global _scheme_service
    if _scheme_service is None:
        _scheme_service = SchemeService()
    return _scheme_service


def get_retrieval_service() -> RetrievalService:
    global _retrieval_service
    if _retrieval_service is None:
        _retrieval_service = RetrievalService()
        _retrieval_service.load()
    return _retrieval_service


def get_rag_service(
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
) -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService(retrieval_service=retrieval_service)
    return _rag_service


@router.get("/health")
def health_check(
    scheme_service: SchemeService = Depends(get_scheme_service),
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
) -> dict:
    """Report backend, SQLite, FAISS vector store, and Groq configuration status."""
    settings = get_settings()
    retrieval_service.load()
    return {
        "status": "ok",
        "service": "SchemeSaathi API",
        "schemes_loaded": scheme_service.count_schemes(),
        "vector_store_ready": retrieval_service.is_ready,
        "indexed_chunks": retrieval_service.total_chunks,
        "groq_configured": bool((settings.groq_api_key or "").strip()),
        "groq_model": settings.groq_model,
        "embedding_model": settings.embedding_model,
    }


@router.get("/schemes", response_model=list[SchemeSummary])
def list_schemes(
    government_level: Optional[Literal["Central", "State"]] = Query(default=None),
    state: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    verification_status: Optional[Literal["verified", "partially_verified", "unverified"]] = Query(default=None),
    search: Optional[str] = Query(default=None),
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> list[SchemeSummary]:
    """Return all schemes matching optional metadata filters."""
    return scheme_service.list_schemes(
        government_level=government_level,
        state=state,
        category=category,
        verification_status=verification_status,
        search=search,
    )


@router.get("/schemes/{scheme_id}", response_model=SchemeDetail)
def get_scheme(
    scheme_id: str,
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> SchemeDetail:
    """Return full details, rules, document checklist, and source provenance for one scheme."""
    scheme = scheme_service.get_scheme_detail(scheme_id)
    if scheme is None:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found.")
    return scheme


@router.post("/eligibility/evaluate", response_model=EligibilityEvaluateResponse)
def evaluate_eligibility(
    payload: EligibilityEvaluateRequest,
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> EligibilityEvaluateResponse:
    """Evaluate a non-PII user profile deterministically against structured scheme rules."""
    schemes = scheme_service.get_all_scheme_details(
        scheme_ids=payload.scheme_ids,
        government_level=payload.government_level,
        state=payload.state_filter,
        category=payload.category_filter,
    )
    results = evaluate_all_schemes(schemes, payload.profile)
    return EligibilityEvaluateResponse(
        total_evaluated=len(results),
        results=results,
    )


@router.post("/eligibility/discover", response_model=DiscoveryResponse)
def discover_schemes_endpoint(
    payload: DiscoveryRequest,
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> DiscoveryResponse:
    """Discovery-first classification grouping schemes by match, follow-up fields, fail, or unverified."""
    schemes = scheme_service.get_all_scheme_details()
    return discover_schemes(schemes, payload.profile, central_only=payload.central_only)


@router.post("/eligibility/check/{scheme_id}", response_model=SchemeCheckResponse)
def check_scheme_endpoint(
    scheme_id: str,
    payload: SchemeCheckRequest,
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> SchemeCheckResponse:
    """Check eligibility for one selected scheme and return only unresolved follow-up fields."""
    scheme = scheme_service.get_scheme_detail(scheme_id)
    if scheme is None:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found.")
    return check_single_scheme(scheme, payload.profile)


@router.post("/schemes/compare", response_model=SchemeComparisonResponse)
def compare_schemes(
    payload: SchemeComparisonRequest,
    scheme_service: SchemeService = Depends(get_scheme_service),
) -> SchemeComparisonResponse:
    """Compare two to four schemes side by side using verified metadata."""
    unique_ids = list(dict.fromkeys(payload.scheme_ids))
    if len(unique_ids) < 2:
        raise HTTPException(status_code=422, detail="Please select at least two distinct schemes to compare.")

    details: list[SchemeDetail] = []
    missing: list[str] = []
    for sid in unique_ids:
        item = scheme_service.get_scheme_detail(sid)
        if item is None:
            missing.append(sid)
        else:
            details.append(item)

    if missing:
        raise HTTPException(status_code=404, detail=f"Scheme(s) not found: {', '.join(missing)}")

    return SchemeComparisonResponse(schemes=details)


@router.get("/retrieval/search", response_model=list[RetrievedChunk])
def search_documents(
    query: str = Query(..., min_length=2, max_length=500),
    top_k: int = Query(default=5, ge=1, le=10),
    scheme_id: Optional[str] = Query(default=None),
    government_level: Optional[Literal["Central", "State"]] = Query(default=None),
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
) -> list[RetrievedChunk]:
    """Direct semantic search endpoint for demonstrating retrieval independently of Groq."""
    return retrieval_service.search(
        query=query,
        top_k=top_k,
        scheme_id=scheme_id,
        government_level=government_level,
    )


@router.post("/chat/ask", response_model=ChatAskResponse)
def ask_assistant(
    payload: ChatAskRequest,
    rag_service: RAGService = Depends(get_rag_service),
) -> ChatAskResponse:
    """Answer user questions grounded in retrieved official scheme documents."""
    return rag_service.ask(payload)
