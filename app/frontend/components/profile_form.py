"""Session-only non-PII user profile form with edit and reset controls."""

from __future__ import annotations

from typing import Any

import streamlit as st

PREFER_NOT_TO_SAY = "Prefer not to say"

INDIAN_STATES = [
    PREFER_NOT_TO_SAY,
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
]

GENDER_OPTIONS = [PREFER_NOT_TO_SAY, "Female", "Male", "Transgender"]
CATEGORY_OPTIONS = [PREFER_NOT_TO_SAY, "General", "OBC", "EBC", "SC", "ST", "EWS", "MBC", "DNT"]
EDUCATION_LEVELS = [
    PREFER_NOT_TO_SAY,
    "Below Class 8",
    "Class 8",
    "Class 9-10",
    "Class 11-12",
    "Diploma / ITI",
    "Undergraduate / Technical Degree",
    "Postgraduate",
    "PhD / Research",
    "Not Studying",
]
EDUCATION_STATUS_OPTIONS = [
    PREFER_NOT_TO_SAY,
    "Enrolled / Studying",
    "Preparing for Competitive Exams",
    "Completed",
    "Not Enrolled",
]
OCCUPATION_OPTIONS = [
    PREFER_NOT_TO_SAY,
    "Student",
    "Unemployed",
    "Self-Employed",
    "Salaried",
    "Farmer",
    "Worker (Beedi/Cine/Mine/Unorganised)",
    "Other",
]
YES_NO_PREFER = [PREFER_NOT_TO_SAY, "Yes", "No"]


def default_profile_state() -> dict[str, Any]:
    return {
        "age": None,
        "state": PREFER_NOT_TO_SAY,
        "district": "",
        "gender": PREFER_NOT_TO_SAY,
        "social_category": PREFER_NOT_TO_SAY,
        "annual_family_income": None,
        "education_level": PREFER_NOT_TO_SAY,
        "education_status": PREFER_NOT_TO_SAY,
        "occupation": PREFER_NOT_TO_SAY,
        "has_disability": PREFER_NOT_TO_SAY,
        "disability_percentage": None,
        "is_orphan_or_single_parent_child": PREFER_NOT_TO_SAY,
        "previous_exam_percentage": None,
        "living_away_from_home_rented": PREFER_NOT_TO_SAY,
    }


def _to_bool_or_none(choice: str) -> bool | None:
    if choice == "Yes":
        return True
    if choice == "No":
        return False
    return None


def _to_str_or_none(choice: str) -> str | None:
    cleaned = (choice or "").strip()
    if not cleaned or cleaned == PREFER_NOT_TO_SAY:
        return None
    return cleaned


def render_profile_form() -> tuple[dict[str, Any] | None, bool]:
    """Render the non-PII user profile form. Returns (api_payload_or_none, submitted)."""
    st.session_state.setdefault("profile_draft", default_profile_state())
    draft = st.session_state["profile_draft"]

    st.caption(
        "Privacy notice: Profile details stay only in your browser session and are never stored permanently. "
        "Do not enter Aadhaar numbers, bank details, or certificate numbers."
    )

    with st.form("user_profile_form", border=True):
        col1, col2, col3 = st.columns(3)

        with col1:
            age_str = st.text_input(
                "Age (optional)",
                value="" if draft["age"] is None else str(draft["age"]),
                placeholder="e.g., 20",
            )
            state = st.selectbox(
                "State of residence",
                INDIAN_STATES,
                index=INDIAN_STATES.index(draft["state"]) if draft["state"] in INDIAN_STATES else 0,
            )
            district = st.text_input(
                "District (optional)",
                value=draft["district"],
                placeholder="e.g., Jaipur",
            )
            gender = st.selectbox(
                "Gender",
                GENDER_OPTIONS,
                index=GENDER_OPTIONS.index(draft["gender"]) if draft["gender"] in GENDER_OPTIONS else 0,
            )

        with col2:
            social_category = st.selectbox(
                "Social category",
                CATEGORY_OPTIONS,
                index=CATEGORY_OPTIONS.index(draft["social_category"])
                if draft["social_category"] in CATEGORY_OPTIONS
                else 0,
            )
            income_str = st.text_input(
                "Annual family income in INR (optional)",
                value="" if draft["annual_family_income"] is None else str(draft["annual_family_income"]),
                placeholder="e.g., 200000",
                help="Leave blank if you prefer not to say.",
            )
            education_level = st.selectbox(
                "Current / target education level",
                EDUCATION_LEVELS,
                index=EDUCATION_LEVELS.index(draft["education_level"])
                if draft["education_level"] in EDUCATION_LEVELS
                else 0,
            )
            education_status = st.selectbox(
                "Education status",
                EDUCATION_STATUS_OPTIONS,
                index=EDUCATION_STATUS_OPTIONS.index(draft["education_status"])
                if draft["education_status"] in EDUCATION_STATUS_OPTIONS
                else 0,
            )

        with col3:
            occupation = st.selectbox(
                "Occupation / status",
                OCCUPATION_OPTIONS,
                index=OCCUPATION_OPTIONS.index(draft["occupation"])
                if draft["occupation"] in OCCUPATION_OPTIONS
                else 0,
            )
            exam_pct_str = st.text_input(
                "Last qualifying exam % (optional)",
                value="" if draft["previous_exam_percentage"] is None else str(draft["previous_exam_percentage"]),
                placeholder="e.g., 82.5",
                help="Used for merit scholarships such as CSSS, NMMSS, or Anuprati.",
            )
            has_disability = st.selectbox(
                "Person with benchmark disability?",
                YES_NO_PREFER,
                index=YES_NO_PREFER.index(draft["has_disability"])
                if draft["has_disability"] in YES_NO_PREFER
                else 0,
            )
            disability_pct_str = st.text_input(
                "Disability % if applicable (optional)",
                value="" if draft["disability_percentage"] is None else str(draft["disability_percentage"]),
                placeholder="e.g., 40",
            )

        with st.expander("Additional scheme-specific conditions (optional)", expanded=False):
            c_a, c_b = st.columns(2)
            with c_a:
                orphan_choice = st.selectbox(
                    "Orphan / lost parent(s) / destitute child?",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["is_orphan_or_single_parent_child"])
                    if draft["is_orphan_or_single_parent_child"] in YES_NO_PREFER
                    else 0,
                    help="Required by schemes such as AICTE Swanath or Rajasthan Palanhar.",
                )
            with c_b:
                rented_choice = st.selectbox(
                    "Living away from hometown in rented accommodation for studies?",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["living_away_from_home_rented"])
                    if draft["living_away_from_home_rented"] in YES_NO_PREFER
                    else 0,
                    help="Required by schemes such as Ambedkar DBT Voucher Yojana.",
                )

        with st.container(horizontal=True, horizontal_alignment="right"):
            reset_clicked = st.form_submit_button("Reset profile", icon=":material/restart_alt:")
            submit_clicked = st.form_submit_button(
                "Evaluate eligibility",
                type="primary",
                icon=":material/fact_check:",
            )

    if reset_clicked:
        st.session_state["profile_draft"] = default_profile_state()
        st.session_state.pop("evaluated_results", None)
        st.session_state.pop("submitted_profile_payload", None)
        st.rerun()

    if not submit_clicked:
        return None, False

    # Validate numeric fields cleanly
    errors: list[str] = []
    age_val: int | None = None
    if age_str.strip():
        try:
            age_val = int(age_str.strip())
            if not (0 <= age_val <= 120):
                errors.append("Age must be between 0 and 120.")
        except ValueError:
            errors.append("Age must be a valid whole number.")

    income_val: int | None = None
    if income_str.strip():
        try:
            income_val = int(income_str.strip().replace(",", ""))
            if income_val < 0:
                errors.append("Annual family income cannot be negative.")
        except ValueError:
            errors.append("Annual family income must be a valid whole number in INR.")

    exam_pct_val: float | None = None
    if exam_pct_str.strip():
        try:
            exam_pct_val = float(exam_pct_str.strip())
            if not (0.0 <= exam_pct_val <= 100.0):
                errors.append("Last qualifying exam percentage must be between 0 and 100.")
        except ValueError:
            errors.append("Last qualifying exam percentage must be numeric.")

    disability_pct_val: int | None = None
    if disability_pct_str.strip():
        try:
            disability_pct_val = int(disability_pct_str.strip())
            if not (0 <= disability_pct_val <= 100):
                errors.append("Disability percentage must be between 0 and 100.")
        except ValueError:
            errors.append("Disability percentage must be a whole number.")

    if errors:
        for err in errors:
            st.error(err, icon=":material/error:")
        return None, False

    st.session_state["profile_draft"] = {
        "age": age_val,
        "state": state,
        "district": district.strip(),
        "gender": gender,
        "social_category": social_category,
        "annual_family_income": income_val,
        "education_level": education_level,
        "education_status": education_status,
        "occupation": occupation,
        "has_disability": has_disability,
        "disability_percentage": disability_pct_val,
        "is_orphan_or_single_parent_child": orphan_choice,
        "previous_exam_percentage": exam_pct_val,
        "living_away_from_home_rented": rented_choice,
    }

    payload = {
        "age": age_val,
        "state": _to_str_or_none(state),
        "district": _to_str_or_none(district),
        "gender": _to_str_or_none(gender),
        "social_category": _to_str_or_none(social_category),
        "annual_family_income": income_val,
        "education_level": _to_str_or_none(education_level),
        "education_status": _to_str_or_none(education_status),
        "occupation": _to_str_or_none(occupation),
        "has_disability": _to_bool_or_none(has_disability),
        "disability_percentage": disability_pct_val,
        "is_orphan_or_single_parent_child": _to_bool_or_none(orphan_choice),
        "previous_exam_percentage": exam_pct_val,
        "living_away_from_home_rented": _to_bool_or_none(rented_choice),
    }
    return payload, True
