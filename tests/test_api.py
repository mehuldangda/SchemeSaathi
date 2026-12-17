"""FastAPI endpoint integration tests using TestClient (with mocked RAG LLM)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.backend.api import routes
from app.backend.main import create_app
from app.backend.schemas.chat import ChatAskResponse, Citation


class _MockRAGService:
    def ask(self, request):
        return ChatAskResponse(
            answer=f"Mock grounded answer for: {request.question} [Source 1]",
            llm_used=True,
            llm_status="generated",
            model_name="openai/gpt-oss-120b",
            citations=[
                Citation(
                    scheme_id="central-pm-usp-csss",
                    scheme_name="PM-USP CSSS",
                    source_document="PM-USP CSSS Updated Guidelines",
                    source_type="PDF",
                    official_source_url="https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf",
                    page_number=2,
                    section="Eligibility",
                    document_date="2024-02-07",
                    excerpt="Students with gross parental/family income upto Rs. 4.5 lakh per annum...",
                )
            ],
            retrieved_chunks=[],
        )


def test_api_endpoints() -> None:
    app = create_app()
    app.dependency_overrides[routes.get_rag_service] = lambda: _MockRAGService()

    with TestClient(app) as client:
        # Health
        h = client.get("/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"
        assert h.json()["schemes_loaded"] == 19
        assert "groq_configured" in h.json()
        assert "groq_model" in h.json()

        # Discovery-first endpoint (state-only & single scheme follow-up)
        disc = client.post("/eligibility/discover", json={"profile": {"state": "Rajasthan"}})
        assert disc.status_code == 200
        assert disc.json()["total_schemes"] == 19
        assert disc.json()["may_apply_count"] == 19

        chk = client.post(
            "/eligibility/check/central-aicte-pragati-degree",
            json={"profile": {"state": "Rajasthan", "is_student": True, "annual_family_income": 200000}},
        )
        assert chk.status_code == 200
        assert chk.json()["missing_fields"] == ["gender", "education_level"]

        chk_missing = client.post("/eligibility/check/nonexistent-id", json={"profile": {}})
        assert chk_missing.status_code == 404

        # List & Get scheme
        schemes = client.get("/schemes", params={"government_level": "State"})
        assert schemes.status_code == 200
        assert len(schemes.json()) == 3

        detail = client.get("/schemes/central-pm-usp-csss")
        assert detail.status_code == 200
        assert detail.json()["scheme_id"] == "central-pm-usp-csss"

        missing = client.get("/schemes/nonexistent-id")
        assert missing.status_code == 404

        # Eligibility evaluation + validation
        bad_eval = client.post("/eligibility/evaluate", json={"profile": {"age": 200}})
        assert bad_eval.status_code == 422

        good_eval = client.post(
            "/eligibility/evaluate",
            json={
                "profile": {
                    "state": "Rajasthan",
                    "gender": "Female",
                    "social_category": "OBC",
                    "annual_family_income": 200000,
                    "education_level": "Undergraduate / Technical Degree",
                    "education_status": "Enrolled / Studying",
                    "previous_exam_percentage": 85.0,
                }
            },
        )
        assert good_eval.status_code == 200
        body = good_eval.json()
        assert body["total_evaluated"] == 19
        assert any(
            r["scheme_id"] == "central-aicte-pragati-degree"
            and r["outcome"] == "Eligible based on available criteria"
            for r in body["results"]
        )

        # Compare schemes
        bad_cmp = client.post("/schemes/compare", json={"scheme_ids": ["central-pm-usp-csss"]})
        assert bad_cmp.status_code == 422

        good_cmp = client.post(
            "/schemes/compare",
            json={"scheme_ids": ["central-pm-usp-csss", "central-aicte-pragati-degree"]},
        )
        assert good_cmp.status_code == 200
        assert len(good_cmp.json()["schemes"]) == 2

        # Chat validation & mocked response
        bad_chat = client.post("/chat/ask", json={"question": "x"})
        assert bad_chat.status_code == 422

        good_chat = client.post("/chat/ask", json={"question": "What is the income limit for CSSS?"})
        assert good_chat.status_code == 200
        assert good_chat.json()["llm_used"] is True
        assert good_chat.json()["citations"][0]["page_number"] == 2
