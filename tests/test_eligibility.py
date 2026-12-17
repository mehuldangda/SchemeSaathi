"""Unit tests for the deterministic rule-based eligibility engine."""

from __future__ import annotations

from app.backend.schemas.profile import UserProfile
from app.backend.schemas.scheme import LeafRule, RuleGroup, SchemeDetail
from app.backend.services.eligibility_engine import evaluate_all_schemes, evaluate_scheme


def _make_scheme(**overrides) -> SchemeDetail:
    base = {
        "scheme_id": "test-scheme",
        "scheme_name": "Test Scholarship Scheme",
        "scheme_category": "Higher Education Scholarship",
        "government_level": "Central",
        "state": "All India",
        "responsible_department": "Ministry of Education",
        "short_purpose": "Financial support for students.",
        "overview": "Test scheme overview.",
        "benefits_summary": "Rs. 12,000/year",
        "official_source_url": "https://scholarships.gov.in/",
        "verification_status": "verified",
        "date_last_verified": "2026-12-17",
        "eligibility_rules": [
            LeafRule(
                field="annual_family_income",
                operator="less_than_or_equal",
                value=450000,
                mandatory=True,
                label="Income limit",
                description="Income must be <= 4.5 lakh",
                source_reference="Guidelines p.2",
                verified=True,
            ),
            LeafRule(
                field="education_level",
                operator="in",
                value=["Undergraduate / Technical Degree", "Postgraduate"],
                mandatory=True,
                label="Degree level",
                description="Must be UG or PG degree",
                source_reference="Guidelines p.1",
                verified=True,
            ),
            LeafRule(
                field="education_status",
                operator="equals",
                value="Enrolled / Studying",
                mandatory=True,
                label="Active enrollment",
                description="Must be currently studying",
                source_reference="Guidelines p.2",
                verified=True,
            ),
        ],
    }
    base.update(overrides)
    return SchemeDetail.model_validate(base)


def test_all_mandatory_conditions_pass() -> None:
    scheme = _make_scheme()
    profile = UserProfile(
        annual_family_income=300000,
        education_level="Undergraduate / Technical Degree",
        education_status="Enrolled / Studying",
    )
    res = evaluate_scheme(scheme, profile)
    assert res.outcome == "Eligible based on available criteria"
    assert res.passed_count == 3
    assert res.failed_count == 0
    assert res.unknown_count == 0


def test_one_mandatory_condition_fails() -> None:
    scheme = _make_scheme()
    profile = UserProfile(
        annual_family_income=500000,
        education_level="Undergraduate / Technical Degree",
        education_status="Enrolled / Studying",
    )
    res = evaluate_scheme(scheme, profile)
    assert res.outcome == "Not eligible based on stated criteria"
    assert res.failed_count == 1
    assert any(c.field == "annual_family_income" and c.status == "FAIL" for c in res.conditions)


def test_income_boundary_values() -> None:
    scheme = _make_scheme()

    # Exactly equal to threshold (450,000 <= 450,000 -> PASS)
    eq_res = evaluate_scheme(
        scheme,
        UserProfile(
            annual_family_income=450000,
            education_level="Postgraduate",
            education_status="Enrolled / Studying",
        ),
    )
    assert eq_res.outcome == "Eligible based on available criteria"

    # Just below threshold (449,999 -> PASS)
    below_res = evaluate_scheme(
        scheme,
        UserProfile(
            annual_family_income=449999,
            education_level="Postgraduate",
            education_status="Enrolled / Studying",
        ),
    )
    assert below_res.outcome == "Eligible based on available criteria"

    # Just above threshold (450,001 -> FAIL)
    above_res = evaluate_scheme(
        scheme,
        UserProfile(
            annual_family_income=450001,
            education_level="Postgraduate",
            education_status="Enrolled / Studying",
        ),
    )
    assert above_res.outcome == "Not eligible based on stated criteria"


def test_missing_profile_info_never_passes() -> None:
    scheme = _make_scheme()
    profile = UserProfile(
        annual_family_income=None,  # Missing
        education_level="Undergraduate / Technical Degree",
        education_status="Enrolled / Studying",
    )
    res = evaluate_scheme(scheme, profile)
    assert res.outcome == "Potentially eligible / More information needed"
    assert res.unknown_count == 1
    assert any(c.field == "annual_family_income" and c.status == "UNKNOWN" for c in res.conditions)


def test_prefer_not_to_say_normalized_to_none() -> None:
    scheme = _make_scheme()
    profile = UserProfile(
        annual_family_income=200000,
        education_level="Prefer not to say",
        education_status="Enrolled / Studying",
    )
    res = evaluate_scheme(scheme, profile)
    assert profile.education_level is None
    assert res.outcome == "Potentially eligible / More information needed"


def test_nested_all_any_conditions_and_between_operator() -> None:
    scheme = _make_scheme(
        eligibility_rules=[
            RuleGroup(
                logic="ANY",
                label="Category or special group",
                description="Either SC/OBC with income <= 8L OR orphan beneficiary",
                source_reference="Guidelines p.2",
                conditions=[
                    RuleGroup(
                        logic="ALL",
                        label="SC/OBC income check",
                        source_reference="Guidelines p.2",
                        conditions=[
                            LeafRule(
                                field="social_category",
                                operator="in",
                                value=["SC", "OBC"],
                                label="SC/OBC",
                                description="Must be SC or OBC",
                                source_reference="Guidelines p.2",
                            ),
                            LeafRule(
                                field="annual_family_income",
                                operator="less_than_or_equal",
                                value=800000,
                                label="Income <= 8L",
                                description="Income <= 8 lakh",
                                source_reference="Guidelines p.2",
                            ),
                        ],
                    ),
                    LeafRule(
                        field="is_orphan_or_single_parent_child",
                        operator="equals",
                        value=True,
                        label="Orphan beneficiary",
                        description="Orphan check",
                        source_reference="Guidelines p.2",
                    ),
                ],
            ),
            LeafRule(
                field="age",
                operator="between",
                value=[17, 30],
                label="Age 17 to 30",
                description="Age between 17 and 30 inclusive",
                source_reference="Guidelines p.3",
            ),
        ]
    )

    # Branch 2 (Orphan) passes even if General & high income
    p1 = UserProfile(
        social_category="General",
        annual_family_income=1200000,
        is_orphan_or_single_parent_child=True,
        age=21,
    )
    assert evaluate_scheme(scheme, p1).outcome == "Eligible based on available criteria"

    # Both ANY branches fail
    p2 = UserProfile(
        social_category="General",
        annual_family_income=1200000,
        is_orphan_or_single_parent_child=False,
        age=21,
    )
    assert evaluate_scheme(scheme, p2).outcome == "Not eligible based on stated criteria"

    # Age out of between bounds
    p3 = UserProfile(
        social_category="SC",
        annual_family_income=400000,
        is_orphan_or_single_parent_child=False,
        age=31,
    )
    assert evaluate_scheme(scheme, p3).outcome == "Not eligible based on stated criteria"


def test_unverified_rule_and_incomplete_scheme() -> None:
    # Scheme with an unverified mandatory rule
    partial_scheme = _make_scheme(
        verification_status="partially_verified",
        eligibility_rules=[
            LeafRule(
                field="state",
                operator="equals",
                value="Rajasthan",
                label="Rajasthan domicile",
                description="Domicile check",
                source_reference="Manual p.2",
                verified=True,
            ),
            LeafRule(
                field="annual_family_income",
                operator="less_than_or_equal",
                value=250000,
                label="Unverified income ceiling",
                description="Scanned PDF",
                source_reference="2021 scanned PDF",
                verified=False,
            ),
        ],
    )
    res_partial = evaluate_scheme(
        partial_scheme, UserProfile(state="Rajasthan", annual_family_income=100000)
    )
    assert res_partial.outcome == "Potentially eligible / More information needed"
    assert any(c.status == "UNKNOWN" and not c.verified for c in res_partial.conditions)

    # Scheme marked unverified with empty rules
    unverified_scheme = _make_scheme(verification_status="unverified", eligibility_rules=[])
    res_unv = evaluate_scheme(unverified_scheme, UserProfile(state="Rajasthan"))
    assert res_unv.outcome == "Unable to determine"


def test_evaluate_all_schemes_ordering() -> None:
    s1 = _make_scheme(scheme_id="s1", scheme_name="Z Eligible")
    s2 = _make_scheme(scheme_id="s2", scheme_name="A Unverified", verification_status="unverified", eligibility_rules=[])
    results = evaluate_all_schemes(
        [s2, s1],
        UserProfile(
            annual_family_income=100000,
            education_level="Postgraduate",
            education_status="Enrolled / Studying",
        ),
    )
    assert [r.scheme_id for r in results] == ["s1", "s2"]


def test_student_sync_and_worker_ward_rule() -> None:
    p_student = UserProfile(is_student=True, residence_type="Not specified")
    assert p_student.education_status == "Enrolled / Studying"
    assert p_student.residence_type is None

    p_non_student = UserProfile(is_student=False)
    assert p_non_student.education_status == "Not Enrolled"

    worker_scheme = _make_scheme(
        eligibility_rules=[
            LeafRule(
                field="annual_family_income",
                operator="less_than_or_equal",
                value=120000,
                label="Income limit",
                description="Income <= 1.2 lakh",
                source_reference="Guidelines p.1",
                verified=True,
            ),
            LeafRule(
                field="is_ward_of_beedi_cine_mine_worker",
                operator="equals",
                value=True,
                label="Worker ward check",
                description="Must be ward of registered Beedi/Cine/Mine worker",
                source_reference="Guidelines p.1",
                verified=True,
            ),
        ]
    )
    assert evaluate_scheme(
        worker_scheme,
        UserProfile(annual_family_income=90000, is_ward_of_beedi_cine_mine_worker=True),
    ).outcome == "Eligible based on available criteria"
    assert evaluate_scheme(
        worker_scheme,
        UserProfile(annual_family_income=90000, is_ward_of_beedi_cine_mine_worker=False),
    ).outcome == "Not eligible based on stated criteria"
    assert evaluate_scheme(
        worker_scheme,
        UserProfile(annual_family_income=90000),
    ).outcome == "Potentially eligible / More information needed"
    assert evaluate_scheme(worker_scheme, UserProfile()).outcome == "Unable to determine"
