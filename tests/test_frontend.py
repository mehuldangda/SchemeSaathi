"""Headless Streamlit UI smoke tests using AppTest (with mocked FastAPI REST client)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

ENTRY_SCRIPT = str(Path(__file__).resolve().parents[1] / "app" / "frontend" / "streamlit_app.py")


class _MockClient:
    def health(self):
        return {
            "status": "ok",
            "schemes_loaded": 19,
            "vector_store_ready": True,
            "indexed_chunks": 1434,
            "gemini_configured": False,
            "gemini_model": "gemini-3.5-flash-lite",
        }

    def list_schemes(self, **kwargs):
        return [
            {
                "scheme_id": "central-pm-usp-csss",
                "scheme_name": "PM-USP CSSS",
                "scheme_category": "Higher Education Scholarship",
                "government_level": "Central",
                "state": "All India",
                "responsible_department": "Ministry of Education",
                "short_purpose": "Support for regular degree students.",
                "benefits_summary": "Rs. 12,000/yr",
                "official_source_url": "https://scholarships.gov.in/",
                "application_portal_url": "https://scholarships.gov.in/",
                "verification_status": "verified",
                "date_last_verified": "2026-12-17",
                "academic_year_or_period": "2026-27",
                "deadlines_text": None,
                "key_conditions_summary": [],
            },
            {
                "scheme_id": "raj-swami-vivekananda-scholarship",
                "scheme_name": "Swami Vivekananda Scholarship (SVS)",
                "scheme_category": "Higher Education & Study Abroad",
                "government_level": "State",
                "state": "Rajasthan",
                "responsible_department": "Dept of College Education, Rajasthan",
                "short_purpose": "Support for Top-50 university admissions.",
                "benefits_summary": "Tuition & living allowance",
                "official_source_url": "https://hte.rajasthan.gov.in/30992",
                "application_portal_url": "https://hte.rajasthan.gov.in/30992",
                "verification_status": "verified",
                "date_last_verified": "2026-12-17",
                "academic_year_or_period": "2026-27",
                "deadlines_text": None,
                "key_conditions_summary": [],
            },
        ]

    def get_scheme(self, scheme_id: str):
        return {
            "scheme_id": scheme_id,
            "scheme_name": "PM-USP CSSS",
            "scheme_category": "Higher Education Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Ministry of Education",
            "short_purpose": "Support for regular degree students.",
            "overview": "Overview text.",
            "benefits_summary": "Rs. 12,000/yr",
            "official_source_url": "https://scholarships.gov.in/",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": "2026-12-17",
            "academic_year_or_period": "2026-27",
            "deadlines_text": None,
            "key_conditions_summary": [],
            "eligibility_summary": ["Income <= Rs. 4.5 lakh"],
            "application_steps": ["Apply on NSP"],
            "documents_checklist": [
                {
                    "name": "Income Certificate",
                    "requirement_type": "officially_required",
                    "notes": "",
                    "source_reference": "Guidelines p.2",
                }
            ],
            "eligibility_rules": [],
            "source_documents": [],
            "limitations_or_notes": "",
        }

    def compare_schemes(self, scheme_ids):
        return {
            "schemes": [self.get_scheme(sid) for sid in scheme_ids],
            "disclaimer": "Informational only.",
        }

    def evaluate_eligibility(self, **kwargs):
        return {
            "total_evaluated": 1,
            "results": [
                {
                    "scheme_id": "central-pm-usp-csss",
                    "scheme_name": "PM-USP CSSS",
                    "government_level": "Central",
                    "state": "All India",
                    "scheme_category": "Higher Education Scholarship",
                    "responsible_department": "Ministry of Education",
                    "short_purpose": "Support for regular degree students.",
                    "official_source_url": "https://scholarships.gov.in/",
                    "verification_status": "verified",
                    "outcome": "Eligible based on available criteria",
                    "conditions": [],
                    "passed_count": 3,
                    "failed_count": 0,
                    "unknown_count": 0,
                    "summary_reason": "All criteria passed.",
                }
            ],
            "disclaimer": "Preliminary only.",
        }

    def ask_assistant(self, **kwargs):
        return {
            "answer": "Grounded answer",
            "llm_used": False,
            "llm_status": "gemini_not_configured",
            "citations": [],
            "retrieved_chunks": [],
            "notice": "No key",
        }


def test_streamlit_pages_render_without_exceptions() -> None:
    mock_client = _MockClient()
    with (
        patch("app.frontend.api_client.SchemeSaathiClient.health", side_effect=mock_client.health),
        patch("app.frontend.api_client.SchemeSaathiClient.list_schemes", side_effect=mock_client.list_schemes),
        patch("app.frontend.api_client.SchemeSaathiClient.get_scheme", side_effect=mock_client.get_scheme),
        patch("app.frontend.api_client.SchemeSaathiClient.compare_schemes", side_effect=mock_client.compare_schemes),
        patch("app.frontend.api_client.SchemeSaathiClient.evaluate_eligibility", side_effect=mock_client.evaluate_eligibility),
        patch("app.frontend.api_client.SchemeSaathiClient.ask_assistant", side_effect=mock_client.ask_assistant),
    ):
        at = AppTest.from_file(ENTRY_SCRIPT, default_timeout=20).run()
        assert not at.exception

        for page_path in [
            "app_pages/find_schemes.py",
            "app_pages/ask_assistant.py",
            "app_pages/compare_schemes.py",
        ]:
            at.switch_page(page_path).run()
            assert not at.exception, f"Exception on {page_path}: {at.exception}"

        # Also test inline Scheme Details rendering inside Find Schemes
        at.session_state["selected_scheme_id"] = "central-pm-usp-csss"
        at.switch_page("app_pages/find_schemes.py").run()
        assert not at.exception
