"""Simplified progressive-disclosure, session-only user profile form."""

from __future__ import annotations

from typing import Any

import streamlit as st

PREFER_NOT_TO_SAY = "Prefer not to say"
NOT_SPECIFIED = "Not specified"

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

CATEGORY_OPTIONS = [PREFER_NOT_TO_SAY, "General", "OBC", "EBC", "SC", "ST", "EWS", "MBC", "DNT"]
STUDENT_OPTIONS = ["Yes", "No", PREFER_NOT_TO_SAY]
GENDER_OPTIONS = [PREFER_NOT_TO_SAY, "Female", "Male", "Transgender"]
RESIDENCE_OPTIONS = [NOT_SPECIFIED, "Rural", "Urban"]
YES_NO_PREFER = [PREFER_NOT_TO_SAY, "Yes", "No"]

EDUCATION_LEVELS = [
    PREFER_NOT_TO_SAY,
    "Class 8",
    "Class 9-10",
    "Class 11-12",
    "Diploma / ITI",
    "Undergraduate / Technical Degree",
    "Postgraduate",
    "PhD / Research",
]

NON_STUDENT_STATUS_OPTIONS = [
    PREFER_NOT_TO_SAY,
    "Preparing for Competitive Exams",
    "Completed",
    "Not Enrolled",
]


def default_profile_state() -> dict[str, Any]:
    return {
        "age": None,
        "state": PREFER_NOT_TO_SAY,
        "annual_family_income": None,
        "social_category": PREFER_NOT_TO_SAY,
        "is_student": "Yes",
        "education_level": PREFER_NOT_TO_SAY,
        "education_status_non_student": PREFER_NOT_TO_SAY,
        "previous_exam_percentage": None,
        "gender": PREFER_NOT_TO_SAY,
        "residence_type": NOT_SPECIFIED,
        "is_minority": PREFER_NOT_TO_SAY,
        "has_disability": PREFER_NOT_TO_SAY,
        "disability_percentage": None,
        "is_orphan_or_single_parent_child": PREFER_NOT_TO_SAY,
        "is_ward_of_beedi_cine_mine_worker": PREFER_NOT_TO_SAY,
    }


def _to_bool_or_none(choice: str) -> bool | None:
    if choice == "Yes":
        return True
    if choice == "No":
        return False
    return None


def _to_str_or_none(choice: str) -> str | None:
    cleaned = (choice or "").strip()
    if not cleaned or cleaned in {PREFER_NOT_TO_SAY, NOT_SPECIFIED}:
        return None
    return cleaned


def _reset_profile() -> None:
    st.session_state["profile_draft"] = default_profile_state()
    for k in list(st.session_state.keys()):
        if k.startswith("prof_w_"):
            st.session_state.pop(k, None)
    st.session_state.pop("evaluated_results", None)
    st.session_state.pop("submitted_profile_payload", None)


def render_profile_form() -> tuple[dict[str, Any] | None, bool]:
    """Render a minimal progressive-disclosure profile form.

    Core fields are shown first; student/disability sub-fields only appear when applicable.
    """
    st.session_state.setdefault("profile_draft", default_profile_state())
    draft = st.session_state["profile_draft"]

    with st.container(border=True):
        st.caption(
            "Session-only privacy: Your inputs stay in this browser session and are never persisted or "
            "asked for Aadhaar, bank details, passwords, or certificate numbers."
        )

        # Core 5 fields
        c1, c2, c3 = st.columns(3)
        with c1:
            age_str = st.text_input(
                "Age (optional)",
                value="" if draft["age"] is None else str(draft["age"]),
                placeholder="e.g., 20",
                key="prof_w_age",
            )
            social_category = st.selectbox(
                "Social category",
                CATEGORY_OPTIONS,
                index=CATEGORY_OPTIONS.index(draft["social_category"])
                if draft["social_category"] in CATEGORY_OPTIONS
                else 0,
                key="prof_w_category",
            )

        with c2:
            state = st.selectbox(
                "State of residence",
                INDIAN_STATES,
                index=INDIAN_STATES.index(draft["state"]) if draft["state"] in INDIAN_STATES else 0,
                key="prof_w_state",
            )
            student_choice = st.segmented_control(
                "Are you currently a student?",
                STUDENT_OPTIONS,
                default=draft["is_student"] if draft["is_student"] in STUDENT_OPTIONS else "Yes",
                key="prof_w_is_student",
            )
            if student_choice is None:
                student_choice = PREFER_NOT_TO_SAY

        with c3:
            income_str = st.text_input(
                "Annual family income in INR (optional)",
                value="" if draft["annual_family_income"] is None else str(draft["annual_family_income"]),
                placeholder="e.g., 250000",
                help="Exact annual household income helps evaluate statutory income limits cleanly. Leave blank if unknown.",
                key="prof_w_income",
            )

        # Progressive disclosure: Student vs Non-student
        education_level = PREFER_NOT_TO_SAY
        exam_pct_str = ""
        non_student_status = PREFER_NOT_TO_SAY

        if student_choice == "Yes":
            s1, s2 = st.columns(2)
            with s1:
                education_level = st.selectbox(
                    "Current education level / course (optional)",
                    EDUCATION_LEVELS,
                    index=EDUCATION_LEVELS.index(draft["education_level"])
                    if draft["education_level"] in EDUCATION_LEVELS
                    else 0,
                    key="prof_w_edu_level",
                )
            with s2:
                exam_pct_str = st.text_input(
                    "Last qualifying exam % (optional — for merit schemes)",
                    value="" if draft["previous_exam_percentage"] is None else str(draft["previous_exam_percentage"]),
                    placeholder="e.g., 82.5",
                    key="prof_w_exam_pct",
                )
        elif student_choice == "No":
            non_student_status = st.selectbox(
                "Current education / exam preparation status (optional)",
                NON_STUDENT_STATUS_OPTIONS,
                index=NON_STUDENT_STATUS_OPTIONS.index(draft["education_status_non_student"])
                if draft["education_status_non_student"] in NON_STUDENT_STATUS_OPTIONS
                else 0,
                key="prof_w_non_student_status",
            )

        # Progressive disclosure: Scheme-specific optional attributes
        with st.expander("Optional scheme-specific criteria (gender, residence, disability, special categories)", expanded=False):
            o1, o2, o3 = st.columns(3)
            with o1:
                gender = st.selectbox(
                    "Gender (relevant for women-specific schemes)",
                    GENDER_OPTIONS,
                    index=GENDER_OPTIONS.index(draft["gender"]) if draft["gender"] in GENDER_OPTIONS else 0,
                    key="prof_w_gender",
                )
                residence_type = st.selectbox(
                    "Residence type (optional)",
                    RESIDENCE_OPTIONS,
                    index=RESIDENCE_OPTIONS.index(draft["residence_type"])
                    if draft["residence_type"] in RESIDENCE_OPTIONS
                    else 0,
                    key="prof_w_residence",
                )
            with o2:
                is_minority = st.selectbox(
                    "Minority community status (optional)",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["is_minority"])
                    if draft["is_minority"] in YES_NO_PREFER
                    else 0,
                    key="prof_w_minority",
                )
                has_disability = st.selectbox(
                    "Benchmark disability (>=40%)?",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["has_disability"])
                    if draft["has_disability"] in YES_NO_PREFER
                    else 0,
                    help="Used for AICTE Saksham and DEPwD Disability Scholarships.",
                    key="prof_w_disability",
                )
            with o3:
                orphan_choice = st.selectbox(
                    "Orphan / Covid-bereaved / Shaheed ward?",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["is_orphan_or_single_parent_child"])
                    if draft["is_orphan_or_single_parent_child"] in YES_NO_PREFER
                    else 0,
                    help="Used for AICTE Swanath and PM CARES Free Coaching.",
                    key="prof_w_orphan",
                )
                worker_choice = st.selectbox(
                    "Parent is a Beedi/Cine/Mine worker?",
                    YES_NO_PREFER,
                    index=YES_NO_PREFER.index(draft["is_ward_of_beedi_cine_mine_worker"])
                    if draft["is_ward_of_beedi_cine_mine_worker"] in YES_NO_PREFER
                    else 0,
                    help="Used for Ministry of Labour Worker Education Assistance.",
                    key="prof_w_worker",
                )

            disability_pct_str = ""
            if has_disability == "Yes":
                disability_pct_str = st.text_input(
                    "Disability percentage (optional)",
                    value="" if draft["disability_percentage"] is None else str(draft["disability_percentage"]),
                    placeholder="e.g., 40",
                    key="prof_w_disability_pct",
                )

        with st.container(horizontal=True, horizontal_alignment="right"):
            reset_clicked = st.button("Reset profile", icon=":material/restart_alt:")
            submit_clicked = st.button(
                "Find matching schemes",
                type="primary",
                icon=":material/fact_check:",
            )

    if reset_clicked:
        _reset_profile()
        st.rerun()

    if not submit_clicked:
        return None, False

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

    is_student_bool = _to_bool_or_none(student_choice)
    edu_status_val: str | None
    if is_student_bool is True:
        edu_status_val = "Enrolled / Studying"
    elif is_student_bool is False:
        edu_status_val = _to_str_or_none(non_student_status) or "Not Enrolled"
    else:
        edu_status_val = None

    st.session_state["profile_draft"] = {
        "age": age_val,
        "state": state,
        "annual_family_income": income_val,
        "social_category": social_category,
        "is_student": student_choice,
        "education_level": education_level,
        "education_status_non_student": non_student_status,
        "previous_exam_percentage": exam_pct_val,
        "gender": gender,
        "residence_type": residence_type,
        "is_minority": is_minority,
        "has_disability": has_disability,
        "disability_percentage": disability_pct_val,
        "is_orphan_or_single_parent_child": orphan_choice,
        "is_ward_of_beedi_cine_mine_worker": worker_choice,
    }

    payload = {
        "age": age_val,
        "state": _to_str_or_none(state),
        "gender": _to_str_or_none(gender),
        "social_category": _to_str_or_none(social_category),
        "annual_family_income": income_val,
        "is_student": is_student_bool,
        "residence_type": _to_str_or_none(residence_type),
        "is_minority": _to_bool_or_none(is_minority),
        "education_level": _to_str_or_none(education_level) if is_student_bool is not False else None,
        "education_status": edu_status_val,
        "has_disability": _to_bool_or_none(has_disability),
        "disability_percentage": disability_pct_val if has_disability == "Yes" else None,
        "is_orphan_or_single_parent_child": _to_bool_or_none(orphan_choice),
        "is_ward_of_beedi_cine_mine_worker": _to_bool_or_none(worker_choice),
        "previous_exam_percentage": exam_pct_val if is_student_bool is not False else None,
    }
    return payload, True
