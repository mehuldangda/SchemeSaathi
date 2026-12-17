"""Minimal Discovery-First profile form and scheme-specific follow-up input form."""

from __future__ import annotations

from typing import Any

import streamlit as st

PREFER_NOT_TO_SAY = "Prefer not to say"
CENTRAL_ONLY_OPTION = "Central Schemes Only (Skip State)"

INDIAN_STATES = [
    "Rajasthan",
    CENTRAL_ONLY_OPTION,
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
STUDENT_OPTIONS = [PREFER_NOT_TO_SAY, "Yes", "No"]


def default_profile_state() -> dict[str, Any]:
    """Return initial session-only profile draft (all optional fields start unset)."""
    return {
        "state": "Rajasthan",
        "central_only": False,
        "age": None,
        "social_category": None,
        "is_student": None,
        "annual_family_income": None,
        "education_level": None,
        "education_status": None,
        "gender": None,
        "previous_exam_percentage": None,
        "has_disability": None,
        "disability_percentage": None,
        "is_orphan_or_single_parent_child": None,
        "is_ward_of_beedi_cine_mine_worker": None,
    }


def _to_bool_or_none(choice: str) -> bool | None:
    if choice == "Yes":
        return True
    if choice == "No":
        return False
    return None


def _to_str_or_none(choice: str) -> str | None:
    cleaned = (choice or "").strip()
    if not cleaned or cleaned in {PREFER_NOT_TO_SAY, CENTRAL_ONLY_OPTION}:
        return None
    return cleaned


def _reset_profile() -> None:
    st.session_state["profile_draft"] = default_profile_state()
    for k in list(st.session_state.keys()):
        if k.startswith("prof_w_") or k.startswith("followup_w_"):
            st.session_state.pop(k, None)
    st.session_state.pop("discovery_results", None)
    st.session_state.pop("submitted_profile_payload", None)
    st.session_state.pop("submitted_central_only", None)
    st.session_state.pop("selected_scheme_id", None)


def build_profile_payload_from_draft(draft: dict[str, Any]) -> dict[str, Any]:
    """Build clean API UserProfile payload from session draft without leaking defaults."""
    payload: dict[str, Any] = {}
    for key in (
        "age",
        "state",
        "social_category",
        "annual_family_income",
        "is_student",
        "education_level",
        "education_status",
        "gender",
        "previous_exam_percentage",
        "has_disability",
        "disability_percentage",
        "is_orphan_or_single_parent_child",
        "is_ward_of_beedi_cine_mine_worker",
    ):
        val = draft.get(key)
        if val is not None:
            payload[key] = val
    return payload


def render_profile_form() -> tuple[dict[str, Any] | None, bool, bool]:
    """Render compact single-page Discovery-First profile form.

    Returns:
        (profile_payload, central_only, submitted)
    """
    st.session_state.setdefault("profile_draft", default_profile_state())
    draft = st.session_state["profile_draft"]

    current_state_choice = (
        CENTRAL_ONLY_OPTION
        if draft.get("central_only")
        else (draft.get("state") or "Rajasthan")
    )
    if current_state_choice not in INDIAN_STATES:
        current_state_choice = "Rajasthan"

    current_cat_choice = draft.get("social_category") or PREFER_NOT_TO_SAY
    if current_cat_choice not in CATEGORY_OPTIONS:
        current_cat_choice = PREFER_NOT_TO_SAY

    if draft.get("is_student") is True:
        current_student_choice = "Yes"
    elif draft.get("is_student") is False:
        current_student_choice = "No"
    else:
        current_student_choice = PREFER_NOT_TO_SAY

    with st.container(border=True):
        st.info(
            "Add more details to receive more relevant scheme suggestions. You can skip any optional field.",
            icon=":material/tune:",
        )
        st.caption(
            "Session-only privacy: Your inputs stay in this browser session. Aadhaar numbers, "
            "bank details, passwords, and certificate IDs are never collected."
        )

        c1, c2 = st.columns(2)
        with c1:
            state_choice = st.selectbox(
                "State of residence (Required — or choose Central Schemes Only)",
                INDIAN_STATES,
                index=INDIAN_STATES.index(current_state_choice),
                key="prof_w_state",
            )
            age_str = st.text_input(
                "Age (optional)",
                value="" if draft.get("age") is None else str(draft["age"]),
                placeholder="e.g., 20 (leave blank to skip)",
                key="prof_w_age",
            )
            student_choice = st.segmented_control(
                "Are you currently a student? (optional)",
                STUDENT_OPTIONS,
                default=current_student_choice,
                key="prof_w_is_student",
            )
            if student_choice is None:
                student_choice = PREFER_NOT_TO_SAY

        with c2:
            social_category = st.selectbox(
                "Social category (optional)",
                CATEGORY_OPTIONS,
                index=CATEGORY_OPTIONS.index(current_cat_choice),
                key="prof_w_category",
            )
            income_str = st.text_input(
                "Annual family income in INR (optional)",
                value="" if draft.get("annual_family_income") is None else str(draft["annual_family_income"]),
                placeholder="e.g., 250000 (never defaults to 0)",
                help="Leave blank if unknown. Missing income stays UNKNOWN rather than 0.",
                key="prof_w_income",
            )

        with st.container(horizontal=True, wrap=True, vertical_alignment="center"):
            submit_clicked = st.button("Discover Relevant Schemes", type="primary", icon=":material/search:")
            st.button("Reset Profile", icon=":material/restart_alt:", on_click=_reset_profile)

    if not submit_clicked:
        return None, bool(draft.get("central_only", False)), False

    errors: list[str] = []
    age_val: int | None = None
    if age_str.strip():
        try:
            age_val = int(age_str.strip())
            if not (0 <= age_val <= 120):
                errors.append("Age must be between 0 and 120.")
        except ValueError:
            errors.append("Age must be a whole number (or leave blank).")

    income_val: int | None = None
    if income_str.strip():
        cleaned_inc = income_str.replace(",", "").strip()
        try:
            income_val = int(cleaned_inc)
            if income_val < 0 or income_val > 100_000_000:
                errors.append("Annual family income must be between 0 and 10,00,00,000 INR.")
        except ValueError:
            errors.append("Annual family income must be a whole number in INR (or leave blank).")

    if errors:
        for err in errors:
            st.error(err, icon=":material/warning:")
        return None, False, False

    is_central_only = state_choice == CENTRAL_ONLY_OPTION
    is_student_bool = _to_bool_or_none(student_choice)

    draft["central_only"] = is_central_only
    draft["state"] = None if is_central_only else _to_str_or_none(state_choice)
    draft["age"] = age_val
    draft["social_category"] = _to_str_or_none(social_category)
    draft["annual_family_income"] = income_val
    draft["is_student"] = is_student_bool
    if is_student_bool is True and draft.get("education_status") is None:
        draft["education_status"] = "Enrolled / Studying"
    elif is_student_bool is False and draft.get("education_status") == "Enrolled / Studying":
        draft["education_status"] = "Not Enrolled"
    elif is_student_bool is None and draft.get("education_status") in ("Enrolled / Studying", "Not Enrolled"):
        draft["education_status"] = None

    return build_profile_payload_from_draft(draft), is_central_only, True


def render_followup_questions_form(
    scheme_id: str,
    missing_specs: list[dict[str, Any]],
) -> tuple[dict[str, Any] | None, bool]:
    """Render one compact form containing only unresolved scheme-specific fields."""
    if not missing_specs:
        return None, False

    with st.container(border=True):
        st.markdown("#### :material/quiz: Complete missing criteria to verify this scheme")
        st.caption(
            "SchemeSaathi asks only the unresolved questions needed for this scheme's official rules. "
            "Leave any field unanswered to keep it as UNKNOWN."
        )

        raw_inputs: dict[str, tuple[str, Any]] = {}
        cols = st.columns(2 if len(missing_specs) > 1 else 1)
        for idx, spec in enumerate(missing_specs):
            field = spec["field"]
            label = spec["label"]
            ftype = spec["input_type"]
            help_text = spec.get("help_text") or None
            widget_key = f"followup_w_{scheme_id}_{field}"

            with cols[idx % len(cols)]:
                if ftype == "select":
                    opts = [PREFER_NOT_TO_SAY] + list(spec.get("options", []))
                    val = st.selectbox(label, opts, key=widget_key, help=help_text)
                    raw_inputs[field] = (ftype, val)
                elif ftype == "boolean":
                    opts = [PREFER_NOT_TO_SAY, "Yes", "No"]
                    val = st.selectbox(label, opts, key=widget_key, help=help_text)
                    raw_inputs[field] = (ftype, val)
                elif ftype in ("number_int", "number_float"):
                    val = st.text_input(
                        label,
                        value="",
                        placeholder=spec.get("placeholder") or "Leave blank if unknown",
                        key=widget_key,
                        help=help_text,
                    )
                    raw_inputs[field] = (ftype, val)

        submitted = st.button(
            "Update & Re-Check Eligibility",
            key=f"followup_submit_{scheme_id}",
            type="primary",
            icon=":material/fact_check:",
        )

    if not submitted:
        return None, False

    updates: dict[str, Any] = {}
    errors: list[str] = []
    spec_map = {s["field"]: s for s in missing_specs}

    for field, (ftype, val) in raw_inputs.items():
        if ftype == "select":
            cleaned = _to_str_or_none(str(val))
            if cleaned is not None:
                updates[field] = cleaned
        elif ftype == "boolean":
            bval = _to_bool_or_none(str(val))
            if bval is not None:
                updates[field] = bval
        elif ftype in ("number_int", "number_float"):
            txt = str(val).replace(",", "").strip()
            if not txt:
                continue
            spec = spec_map[field]
            try:
                num = int(txt) if ftype == "number_int" else float(txt)
                min_v = spec.get("min_value")
                max_v = spec.get("max_value")
                if min_v is not None and num < min_v:
                    errors.append(f"{spec['label']} must be >= {min_v}.")
                elif max_v is not None and num > max_v:
                    errors.append(f"{spec['label']} must be <= {max_v}.")
                else:
                    updates[field] = num
            except ValueError:
                errors.append(f"Please enter a valid numeric value for '{spec['label']}'.")

    if errors:
        for err in errors:
            st.error(err, icon=":material/warning:")
        return None, False

    return updates, True
