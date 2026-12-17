"""Tests for FAISS indexing, metadata-filtered retrieval, and RAG grounding/fallbacks."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import faiss
import numpy as np
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from app.backend.config import PROJECT_ROOT
from app.backend.schemas.chat import ChatAskRequest
from app.backend.services.rag_service import RAGService
from app.backend.services.retrieval_service import RetrievalService


class _DeterministicEmbedder:
    """Fast local bag-of-keywords embedder for unit tests (avoids loading HF model in unit tests)."""

    KEYWORDS = [
        "csss",
        "income",
        "scholarship",
        "pragati",
        "girl",
        "aicte",
        "saksham",
        "disability",
        "vivekananda",
        "merit",
        "nirf",
        "rajasthan",
    ]

    def embed_texts(self, texts, batch_size=32):
        vecs = []
        for t in texts:
            tl = t.lower()
            v = np.array([float(tl.count(k)) for k in self.KEYWORDS], dtype=np.float32)
            norm = np.linalg.norm(v)
            if norm > 0:
                v = v / norm
            else:
                v[0] = 0.0
            vecs.append(v)
        return np.vstack(vecs).astype(np.float32)

    def embed_query(self, query: str):
        return self.embed_texts([query])


def _build_temp_vector_store(tmp_path: Path) -> Path:
    chunks = [
        {
            "chunk_id": "c1",
            "text": "PM-USP CSSS provides Rs. 12,000/annum scholarship to students with parental income up to Rs. 4.5 lakh.",
            "scheme_id": "central-pm-usp-csss",
            "scheme_name": "PM-USP CSSS",
            "government_level": "Central",
            "source_document": "PM-USP CSSS Updated Guidelines",
            "source_type": "PDF",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf",
            "page_number": 2,
            "section": "Eligibility",
            "department": "Ministry of Education",
            "state": "All India",
            "document_date": "2024-02-07",
        },
        {
            "chunk_id": "c2",
            "text": "AICTE Pragati scholarship supports girl students in technical degree courses with family income up to Rs. 8 lakh.",
            "scheme_id": "central-aicte-pragati-degree",
            "scheme_name": "AICTE Pragati (Degree)",
            "government_level": "Central",
            "source_document": "AICTE Pragati Guidelines",
            "source_type": "PDF",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_G.pdf",
            "page_number": 2,
            "section": "Eligibility",
            "department": "AICTE",
            "state": "All India",
            "document_date": "2020-07",
        },
        {
            "chunk_id": "c3",
            "text": "Swami Vivekananda Scholarship in Rajasthan funds merit students in NIRF Top-50 institutions.",
            "scheme_id": "raj-swami-vivekananda-scholarship",
            "scheme_name": "Swami Vivekananda Scholarship (SVS)",
            "government_level": "State",
            "source_document": "SVS FAQs 2026-27",
            "source_type": "FAQ",
            "official_source_url": "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/Images/3b11c0d3-d172-42b6-b101-c579562b4a03.pdf",
            "page_number": 1,
            "section": "Eligibility",
            "department": "Dept of College Education, Rajasthan",
            "state": "Rajasthan",
            "document_date": "2026",
        },
    ]
    embedder = _DeterministicEmbedder()
    vecs = embedder.embed_texts([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)

    vs_dir = tmp_path / "vector_store"
    vs_dir.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(vs_dir / "index.faiss"))
    (vs_dir / "chunks_metadata.json").write_text(json.dumps(chunks), encoding="utf-8")
    return vs_dir


def test_faiss_save_load_and_filtered_retrieval(tmp_path: Path) -> None:
    vs_dir = _build_temp_vector_store(tmp_path)
    retriever = RetrievalService(vector_store_dir=vs_dir)
    retriever._embedder = _DeterministicEmbedder()
    assert retriever.load()
    assert retriever.is_ready
    assert retriever.total_chunks == 3

    res = retriever.search("CSSS income scholarship", top_k=2)
    assert len(res) >= 1
    assert res[0].scheme_id == "central-pm-usp-csss"
    assert res[0].page_number == 2

    state_res = retriever.search("vivekananda nirf rajasthan", top_k=2, government_level="State")
    assert len(state_res) == 1
    assert state_res[0].scheme_id == "raj-swami-vivekananda-scholarship"


def test_rag_unrelated_query_and_missing_api_key(tmp_path: Path) -> None:
    vs_dir = _build_temp_vector_store(tmp_path)
    retriever = RetrievalService(vector_store_dir=vs_dir)
    retriever._embedder = _DeterministicEmbedder()

    rag = RAGService(retrieval_service=retriever)

    # Unrelated question -> zero keyword overlap -> insufficient_evidence
    unrel = rag.ask(ChatAskRequest(question="How to bake a chocolate cake in a microwave?"))
    assert unrel.llm_used is False
    assert unrel.llm_status == "insufficient_evidence"
    assert unrel.citations == []

    # Missing Groq API key -> retrieval works, honest notice, no fake LLM answer
    with patch("app.backend.services.rag_service.get_settings") as mock_settings:
        mock_settings.return_value.groq_api_key = ""
        mock_settings.return_value.groq_model = "openai/gpt-oss-120b"
        mock_settings.return_value.groq_timeout_seconds = 20.0
        mock_settings.return_value.groq_max_tokens = 1024
        mock_settings.return_value.groq_temperature = 0.1
        no_key = rag.ask(ChatAskRequest(question="What is CSSS income scholarship limit?"))
        assert no_key.llm_used is False
        assert no_key.llm_status == "groq_not_configured"
        assert len(no_key.citations) >= 1
        assert no_key.citations[0].page_number == 2


def test_rag_with_mocked_llm_and_groq_error_handling(tmp_path: Path) -> None:
    vs_dir = _build_temp_vector_store(tmp_path)
    retriever = RetrievalService(vector_store_dir=vs_dir)
    retriever._embedder = _DeterministicEmbedder()

    fake_llm = GenericFakeChatModel(
        messages=iter([AIMessage(content="Under CSSS, the parental income limit is Rs. 4.5 lakh [Source 1].")])
    )
    rag = RAGService(retrieval_service=retriever, llm_client=fake_llm, sleep_fn=lambda _: None)

    with patch("app.backend.services.rag_service.get_settings") as mock_settings:
        mock_settings.return_value.groq_api_key = "gsk-dummy-test-key"
        mock_settings.return_value.groq_model = "openai/gpt-oss-120b"
        mock_settings.return_value.groq_timeout_seconds = 20.0
        mock_settings.return_value.groq_max_tokens = 1024
        mock_settings.return_value.groq_temperature = 0.1
        ok_resp = rag.ask(ChatAskRequest(question="What is the CSSS income limit?"))
        assert ok_resp.llm_used is True
        assert ok_resp.llm_status == "generated"
        assert "4.5 lakh" in ok_resp.answer
        assert ok_resp.citations[0].scheme_id == "central-pm-usp-csss"

    class _StatusError(RuntimeError):
        def __init__(self, msg: str, status_code: int) -> None:
            super().__init__(msg)
            self.status_code = status_code

    class _ConfigurableFailLLM:
        def __init__(self, exc: Exception) -> None:
            self.exc = exc
            self.calls = 0

        def __call__(self, *args, **kwargs):
            self.calls += 1
            raise self.exc

        def invoke(self, *args, **kwargs):
            self.calls += 1
            raise self.exc

    error_cases = [
        (_StatusError("429 Too Many Requests rate_limit_exceeded", 429), "groq_rate_limit", 3),
        (_StatusError("Invalid API key provided", 401), "groq_auth_error", 1),
        (_StatusError("404 model_not_found", 404), "groq_model_not_found", 1),
        (_StatusError("400 bad request", 400), "groq_bad_request", 1),
        (_StatusError("413 Payload Too Large", 413), "groq_payload_too_large", 1),
        (TimeoutError("Request timed out"), "groq_timeout", 3),
        (_StatusError("503 Service Unavailable", 503), "groq_upstream_error", 3),
    ]

    for exc, expected_status, expected_calls in error_cases:
        failing_llm = _ConfigurableFailLLM(exc)
        rag_err = RAGService(retrieval_service=retriever, llm_client=failing_llm, sleep_fn=lambda _: None)
        with patch("app.backend.services.rag_service.get_settings") as mock_settings:
            mock_settings.return_value.groq_api_key = "gsk-dummy-test-key"
            mock_settings.return_value.groq_model = "openai/gpt-oss-120b"
            mock_settings.return_value.groq_timeout_seconds = 20.0
            mock_settings.return_value.groq_max_tokens = 1024
            mock_settings.return_value.groq_temperature = 0.1
            resp = rag_err.ask(ChatAskRequest(question="What is the CSSS income limit?"))
            assert resp.llm_used is False
            assert resp.llm_status == expected_status
            assert failing_llm.calls == expected_calls
            assert len(resp.citations) >= 1
            assert len(resp.retrieved_chunks) >= 1


def test_production_vector_store_exists_if_built() -> None:
    """Verify the built production FAISS index loads cleanly and preserves chunk metadata."""
    vs_dir = PROJECT_ROOT / "data" / "vector_store"
    if not (vs_dir / "index.faiss").exists():
        return
    retriever = RetrievalService(vector_store_dir=vs_dir)
    assert retriever.load()
    assert retriever.total_chunks > 100


def test_scheme_filtered_generic_question_retrieves_target_scheme(tmp_path: Path) -> None:
    """Generic questions like 'what is this scheme for' must still find chunks of a selected scheme."""
    vs_dir = _build_temp_vector_store(tmp_path)
    retriever = RetrievalService(vector_store_dir=vs_dir)
    retriever._embedder = _DeterministicEmbedder()
    fake_llm = GenericFakeChatModel(
        messages=iter([AIMessage(content="AICTE Pragati supports girl students in technical degree courses [Source 1].")])
    )
    rag = RAGService(retrieval_service=retriever, llm_client=fake_llm)
    with patch("app.backend.services.rag_service.get_settings") as mock_settings:
        mock_settings.return_value.groq_api_key = "gsk-dummy-test-key"
        mock_settings.return_value.groq_model = "openai/gpt-oss-120b"
        mock_settings.return_value.groq_timeout_seconds = 20.0
        mock_settings.return_value.groq_max_tokens = 1024
        mock_settings.return_value.groq_temperature = 0.1
        resp = rag.ask(
            ChatAskRequest(
                question="what is this scheme for",
                scheme_id="central-aicte-pragati-degree",
                top_k=3,
            )
        )
        assert resp.llm_used is True
        assert resp.citations[0].scheme_id == "central-aicte-pragati-degree"
