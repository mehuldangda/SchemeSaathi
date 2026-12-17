"""Headless Streamlit UI smoke tests using AppTest (with mocked FastAPI REST client)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from app.frontend.api_client import BackendAPIError, SchemeSaathiClient

ENTRY_SCRIPT = str(Path(__file__).resolve().parents[1] / "app" / "frontend" / "streamlit_app.py")


class _MockClient:
    def health(self):
        return {
            "status": "ok",
            "schemes_loaded": 19,
            "vector_store_ready": True,
            "indexed_chunks": 1434,
            "groq_configured": False,
            "groq_model": "openai/gpt-oss-120b",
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
            "llm_status": "groq_not_configured",
            "citations": [],
            "retrieved_chunks": [],
            "notice": "No key",
        }

    def discover_schemes(self, **kwargs):
        return {
            "total_schemes": 1,
            "matches_count": 0,
            "may_apply_count": 1,
            "not_eligible_count": 0,
            "unable_count": 0,
            "matches": [],
            "may_apply": [
                {
                    "scheme_id": "central-aicte-pragati-degree",
                    "scheme_name": "AICTE Pragati (Degree)",
                    "government_level": "Central",
                    "state": "All India",
                    "scheme_category": "Technical Education",
                    "responsible_department": "AICTE",
                    "short_purpose": "Supports girl students.",
                    "benefits_summary": "Rs. 50,000/yr",
                    "official_source_url": "https://scholarships.gov.in/",
                    "verification_status": "verified",
                    "discovery_bucket": "May Apply — More Details Needed",
                    "summary_reason": "Needs gender and course info.",
                    "missing_fields": ["gender", "education_level"],
                    "missing_field_specs": [],
                    "eligibility_result": {
                        "scheme_id": "central-aicte-pragati-degree",
                        "scheme_name": "AICTE Pragati (Degree)",
                        "government_level": "Central",
                        "state": "All India",
                        "scheme_category": "Technical Education",
                        "responsible_department": "AICTE",
                        "short_purpose": "Supports girl students.",
                        "official_source_url": "https://scholarships.gov.in/",
                        "verification_status": "verified",
                        "outcome": "Potentially eligible / More information needed",
                        "conditions": [],
                        "passed_count": 1,
                        "failed_count": 0,
                        "unknown_count": 2,
                        "summary_reason": "Missing fields",
                    },
                    "limitations_or_notes": "AICTE approval verified at institute level.",
                }
            ],
            "not_eligible": [],
            "unable_to_assess": [],
            "disclaimer": "Preliminary only.",
        }

    def check_scheme_eligibility(self, scheme_id, profile):
        return {
            "scheme_id": scheme_id,
            "scheme_name": "PM-USP CSSS",
            "discovery_bucket": "May Apply — More Details Needed",
            "eligibility_result": self.evaluate_eligibility()["results"][0],
            "missing_fields": ["previous_exam_percentage"],
            "missing_field_specs": [
                {
                    "field": "previous_exam_percentage",
                    "label": "Qualifying exam %?",
                    "input_type": "number_float",
                    "options": [],
                    "min_value": 0.0,
                    "max_value": 100.0,
                    "placeholder": "80",
                    "help_text": "Merit cutoff",
                }
            ],
            "limitations_or_notes": "",
            "disclaimer": "Preliminary only.",
        }


def test_streamlit_pages_render_without_exceptions() -> None:
    mock_client = _MockClient()
    with (
        patch("app.frontend.api_client.SchemeSaathiClient.health", side_effect=mock_client.health),
        patch("app.frontend.api_client.SchemeSaathiClient.list_schemes", side_effect=mock_client.list_schemes),
        patch("app.frontend.api_client.SchemeSaathiClient.get_scheme", side_effect=mock_client.get_scheme),
        patch("app.frontend.api_client.SchemeSaathiClient.compare_schemes", side_effect=mock_client.compare_schemes),
        patch("app.frontend.api_client.SchemeSaathiClient.evaluate_eligibility", side_effect=mock_client.evaluate_eligibility),
        patch("app.frontend.api_client.SchemeSaathiClient.discover_schemes", side_effect=mock_client.discover_schemes),
        patch(
            "app.frontend.api_client.SchemeSaathiClient.check_scheme_eligibility",
            side_effect=mock_client.check_scheme_eligibility,
        ),
        patch("app.frontend.api_client.SchemeSaathiClient.ask_assistant", side_effect=mock_client.ask_assistant),
    ):
        at = AppTest.from_file(ENTRY_SCRIPT, default_timeout=20).run()
        assert not at.exception

        # Toggle theme to dark and confirm zero exceptions
        at.session_state["ui_theme"] = "dark"
        at.run()
        assert not at.exception

        for page_path in [
            "app_pages/find_schemes.py",
            "app_pages/ask_assistant.py",
            "app_pages/compare_schemes.py",
        ]:
            at.switch_page(page_path).run()
            assert not at.exception, f"Exception on {page_path}: {at.exception}"

        # Test inline Check Eligibility + follow-up rendering inside Find Schemes
        at.session_state["selected_scheme_id"] = "central-pm-usp-csss"
        at.switch_page("app_pages/find_schemes.py").run()
        assert not at.exception


def test_api_client_error_classification() -> None:
    client = SchemeSaathiClient(base_url="http://127.0.0.1:8000")

    with patch("app.frontend.api_client.httpx.Client.request", side_effect=httpx.ReadTimeout("timed out")):
        with pytest.raises(BackendAPIError) as exc_info:
            client.health()
        assert exc_info.value.error_kind == "timeout"

    with patch(
        "app.frontend.api_client.httpx.Client.request",
        side_effect=httpx.ConnectError("connection refused"),
    ):
        with pytest.raises(BackendAPIError) as exc_info:
            client.health()
        assert exc_info.value.error_kind == "connect"
