"""Deterministic Discovery-First and scheme-specific follow-up resolution tests."""

from __future__ import annotations

from app.backend.schemas.profile import UserProfile
from app.backend.schemas.scheme import LeafRule, RuleGroup, SchemeDetail
from app.backend.services.discovery_service import check_single_scheme, discover_schemes
from app.backend.services.field_registry import FIELD_REGISTRY
from app.backend.services.scheme_service import SchemeService


def _all_manifest_rule_fields(schemes: list[SchemeDetail]) -> set[str]:
    fields: set[str] = set()

    def walk(node) -> None:
        if isinstance(node, RuleGroup):
            for c in node.conditions:
                walk(c)
        else:
            fields.add(node.field)

    for s in schemes:
        for r in s.eligibility_rules:
            walk(r)
    return fields


def test_field_registry_covers_every_active_scheme_field() -> None:
    schemes = SchemeService().get_all_scheme_details()
    assert len(schemes) == 19
    fields = _all_manifest_rule_fields(schemes)
    missing = fields - set(FIELD_REGISTRY.keys())
    assert not missing, f"Missing fields in FIELD_REGISTRY: {missing}"


def test_state_only_and_central_only_discovery() -> None:
    schemes = SchemeService().get_all_scheme_details()

    state_only = discover_schemes(schemes, UserProfile(state="Rajasthan"))
    assert state_only.total_schemes == 19
    assert state_only.not_eligible_count == 0
    assert state_only.may_apply_count == 19
    assert state_only.unable_count == 0

    central_only = discover_schemes(schemes, UserProfile(), central_only=True)
    assert central_only.total_schemes == 16
    assert all(x.government_level == "Central" for x in central_only.may_apply)


def test_omitted_income_never_defaults_to_zero() -> None:
    schemes = SchemeService().get_all_scheme_details()
    res = discover_schemes(schemes, UserProfile(state="Rajasthan", social_category="General"))
    csss = next(x for x in res.may_apply if x.scheme_id == "central-pm-usp-csss")
    assert "annual_family_income" in csss.missing_fields
    income_cond = next(c for c in csss.eligibility_result.conditions if c.field == "annual_family_income")
    assert income_cond.status == "UNKNOWN"
    assert income_cond.user_value is None


def test_nested_any_all_avoids_irrelevant_followup_questions() -> None:
    schemes = SchemeService().get_all_scheme_details()
    coaching = next(s for s in schemes if s.scheme_id == "central-free-coaching-sc-obc-pmcares")

    # ST fails Branch 1 (SC/OBC + income) inside ANY, so ONLY Branch 2 (orphan/PM CARES) can resolve ANY.
    # Therefore annual_family_income inside Branch 1 must NOT be asked!
    c_st = check_single_scheme(coaching, UserProfile(state="Rajasthan", social_category="ST"))
    assert c_st.discovery_bucket == "May Apply — More Details Needed"
    assert "is_orphan_or_single_parent_child" in c_st.missing_fields
    assert "annual_family_income" not in c_st.missing_fields

    # Once orphan branch is True, ANY group resolves to PASS -> no category/income asked.
    c_pm = check_single_scheme(
        coaching,
        UserProfile(
            is_orphan_or_single_parent_child=True,
            previous_exam_percentage=62.0,
            education_status="Preparing for Competitive Exams",
        ),
    )
    assert c_pm.discovery_bucket == "Matches Your Profile"
    assert c_pm.missing_fields == []


def test_incomplete_unverified_scheme_goes_to_unable_without_questions() -> None:
    unverified_scheme = SchemeDetail(
        scheme_id="test-unverified",
        scheme_name="Unverified Scheme",
        scheme_category="Welfare",
        government_level="State",
        state="Rajasthan",
        responsible_department="SJED",
        short_purpose="Test",
        overview="Test",
        benefits_summary="Test",
        official_source_url="https://sje.rajasthan.gov.in/",
        verification_status="unverified",
        date_last_verified="2026-12-17",
        eligibility_rules=[
            LeafRule(
                field="annual_family_income",
                operator="less_than_or_equal",
                value=250000,
                label="Income",
                description="Income check",
                source_reference="Scanned PDF",
                verified=False,
            )
        ],
    )
    res = discover_schemes([unverified_scheme], UserProfile(state="Rajasthan"))
    assert res.unable_count == 1
    assert res.may_apply_count == 0
    assert res.unable_to_assess[0].missing_fields == []


def test_rajasthan_st_and_aicte_pragati_regressions() -> None:
    schemes = SchemeService().get_all_scheme_details()

    # Regression 1: Rajasthan ST discovery + targeted completion
    st_disc = discover_schemes(schemes, UserProfile(state="Rajasthan", social_category="ST"))
    assert any(x.scheme_id == "raj-pms-st" for x in st_disc.may_apply)
    assert any(x.scheme_id == "raj-pms-obc-ebc-dnt" for x in st_disc.not_eligible)

    raj_st = next(s for s in schemes if s.scheme_id == "raj-pms-st")
    st_final = check_single_scheme(
        raj_st,
        UserProfile(
            state="Rajasthan",
            social_category="ST",
            annual_family_income=180000,
            is_student=True,
            education_level="Undergraduate / Technical Degree",
        ),
    )
    assert st_final.discovery_bucket == "Matches Your Profile"
    assert st_final.eligibility_result.outcome == "Eligible based on available criteria"

    # Regression 2: AICTE Pragati Degree progressive verification
    pragati = next(s for s in schemes if s.scheme_id == "central-aicte-pragati-degree")
    step1 = check_single_scheme(
        pragati, UserProfile(state="Rajasthan", annual_family_income=300000, is_student=True)
    )
    assert step1.discovery_bucket == "May Apply — More Details Needed"
    assert step1.missing_fields == ["gender", "education_level"]

    # Male immediately fails
    step2_male = check_single_scheme(
        pragati, UserProfile(state="Rajasthan", annual_family_income=300000, is_student=True, gender="Male")
    )
    assert step2_male.discovery_bucket == "Not Eligible / Does Not Match"
    assert step2_male.eligibility_result.outcome == "Not eligible based on stated criteria"

    # Female still needs education_level (no repeated gender question)
    step2_female = check_single_scheme(
        pragati, UserProfile(state="Rajasthan", annual_family_income=300000, is_student=True, gender="Female")
    )
    assert step2_female.discovery_bucket == "May Apply — More Details Needed"
    assert step2_female.missing_fields == ["education_level"]

    # Female + Technical Degree completes machine-checkable rules + shows institutional verification note
    step3_ok = check_single_scheme(
        pragati,
        UserProfile(
            state="Rajasthan",
            annual_family_income=300000,
            is_student=True,
            gender="Female",
            education_level="Undergraduate / Technical Degree",
        ),
    )
    assert step3_ok.discovery_bucket == "Matches Your Profile"
    assert "AICTE" in step3_ok.limitations_or_notes
