"""Canonical registry mapping rule field keys to human-friendly UI questions and constraints."""

from __future__ import annotations

from app.backend.schemas.profile import FollowUpFieldSpec

FIELD_REGISTRY: dict[str, FollowUpFieldSpec] = {
    "state": FollowUpFieldSpec(
        field="state",
        label="What is your permanent state / domicile of residence?",
        input_type="select",
        options=[
            "Rajasthan",
            "Andhra Pradesh",
            "Assam",
            "Bihar",
            "Chhattisgarh",
            "Delhi",
            "Gujarat",
            "Haryana",
            "Himachal Pradesh",
            "Jammu and Kashmir",
            "Jharkhand",
            "Karnataka",
            "Kerala",
            "Madhya Pradesh",
            "Maharashtra",
            "Odisha",
            "Punjab",
            "Tamil Nadu",
            "Telangana",
            "Uttar Pradesh",
            "Uttarakhand",
            "West Bengal",
            "Other State / UT",
        ],
        help_text="Required to check domicile eligibility for state-level schemes.",
    ),
    "age": FollowUpFieldSpec(
        field="age",
        label="What is your age (in years)?",
        input_type="number_int",
        min_value=5.0,
        max_value=100.0,
        placeholder="e.g., 21",
        help_text="Used only where guidelines enforce an upper or lower age cutoff.",
    ),
    "social_category": FollowUpFieldSpec(
        field="social_category",
        label="What is your social category?",
        input_type="select",
        options=["General", "OBC", "EBC", "SC", "ST", "EWS", "MBC", "DNT"],
        help_text="Official scheme category under which reservation or post-matric aid applies.",
    ),
    "annual_family_income": FollowUpFieldSpec(
        field="annual_family_income",
        label="What is your total annual family income (in INR)?",
        input_type="number_int",
        min_value=0.0,
        max_value=100_000_000.0,
        placeholder="e.g., 250000",
        help_text="Exact annual parental/family income from all sources. Leave blank if unknown.",
    ),
    "education_status": FollowUpFieldSpec(
        field="education_status",
        label="What is your current education / enrollment status?",
        input_type="select",
        options=[
            "Enrolled / Studying",
            "Preparing for Competitive Exams",
            "Completed",
            "Not Enrolled",
        ],
        help_text="Determines whether you meet active admission or exam-preparation criteria.",
    ),
    "education_level": FollowUpFieldSpec(
        field="education_level",
        label="Which education level / course are you currently enrolled in?",
        input_type="select",
        options=[
            "Class 8",
            "Class 9-10",
            "Class 11-12",
            "Diploma / ITI",
            "Undergraduate / Technical Degree",
            "Postgraduate",
            "PhD / Research",
        ],
        help_text="Match the course level stated in the official scheme guidelines.",
    ),
    "gender": FollowUpFieldSpec(
        field="gender",
        label="What is the applicant's gender?",
        input_type="select",
        options=["Female", "Male", "Transgender"],
        help_text="Asked only for schemes restricted to specific genders (e.g., AICTE Pragati for girl students).",
    ),
    "previous_exam_percentage": FollowUpFieldSpec(
        field="previous_exam_percentage",
        label="What percentage / marks did you score in the last qualifying examination?",
        input_type="number_float",
        min_value=0.0,
        max_value=100.0,
        placeholder="e.g., 82.5",
        help_text="Required by merit-based schemes (Class 12 / previous board / qualifying exam %).",
    ),
    "has_disability": FollowUpFieldSpec(
        field="has_disability",
        label="Do you have a certified benchmark disability (>= 40%)?",
        input_type="boolean",
        options=["Yes", "No"],
        help_text="Required for AICTE Saksham and DEPwD Disability Scholarships.",
    ),
    "disability_percentage": FollowUpFieldSpec(
        field="disability_percentage",
        label="What is your certified disability percentage (%)?",
        input_type="number_int",
        min_value=0.0,
        max_value=100.0,
        placeholder="e.g., 45",
        help_text="Official PwD threshold in Saksham and DEPwD guidelines is at least 40%.",
    ),
    "is_orphan_or_single_parent_child": FollowUpFieldSpec(
        field="is_orphan_or_single_parent_child",
        label="Are you an orphan, COVID-bereaved (PM CARES) child, or ward of Shaheed Armed Forces / Central Paramilitary personnel?",
        input_type="boolean",
        options=["Yes", "No"],
        help_text="Checked by AICTE Swanath and the PM CARES branch of the Free Coaching scheme.",
    ),
    "is_ward_of_beedi_cine_mine_worker": FollowUpFieldSpec(
        field="is_ward_of_beedi_cine_mine_worker",
        label="Is either parent a registered Beedi, Cine, or Iron/Manganese/Chrome/Limestone/Dolomite Mine worker?",
        input_type="boolean",
        options=["Yes", "No"],
        help_text="Required by the Ministry of Labour & Employment Post-Matric Education Assistance scheme.",
    ),
}


def get_field_specs(field_names: list[str]) -> list[FollowUpFieldSpec]:
    """Return ordered FollowUpFieldSpec definitions for unresolved rule fields."""
    specs: list[FollowUpFieldSpec] = []
    for name in field_names:
        if name in FIELD_REGISTRY:
            specs.append(FIELD_REGISTRY[name])
    return specs
