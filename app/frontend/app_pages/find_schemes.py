"""Find Schemes page: Discovery First -> Scheme Selection -> Scheme-Specific Follow-Up Verification."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.layout import render_footer, render_page_header
from app.frontend.components.profile_form import (
    build_profile_payload_from_draft,
    default_profile_state,
    render_followup_questions_form,
    render_profile_form,
)
from app.frontend.components.scheme_cards import (
    render_discovery_card,
    render_scheme_detail_view,
)

client = get_api_client()


def open_scheme_check(scheme_id: str) -> None:
    st.session_state["selected_scheme_id"] = scheme_id
    st.rerun()


def close_scheme_check() -> None:
    st.session_state["selected_scheme_id"] = None
    st.rerun()


def ask_about_scheme(scheme_id: str) -> None:
    st.session_state["chat_scheme_filter"] = scheme_id
    st.switch_page("app_pages/ask_assistant.py")


# -----------------------------------------------------------------------------
# Stage 2 & 3: Selected Scheme Verification + Unresolved Follow-Up Questions
# -----------------------------------------------------------------------------
selected_id = st.session_state.get("selected_scheme_id")
if selected_id:
    render_page_header(
        "STEP 02 · CHECK SCHEME ELIGIBILITY",
        "Verify scheme eligibility & required documents",
        "Answer only unresolved scheme-specific questions, inspect rules, and review your official document checklist.",
    )
    st.session_state.setdefault("profile_draft", default_profile_state())
    session_profile = st.session_state.get("submitted_profile_payload")
    if session_profile is None:
        session_profile = build_profile_payload_from_draft(st.session_state["profile_draft"])

    try:
        detail = client.get_scheme(selected_id)
        check_res = client.check_scheme_eligibility(selected_id, session_profile)
    except BackendAPIError as exc:
        st.error(str(exc), icon=":material/error:")
        if st.button("Back to discovery results", icon=":material/arrow_back:"):
            close_scheme_check()
        render_footer()
        st.stop()

    missing_specs = check_res.get("missing_field_specs", [])
    if missing_specs and check_res.get("discovery_bucket") == "May Apply — More Details Needed":
        updates, updated_submitted = render_followup_questions_form(selected_id, missing_specs)
        if updated_submitted and updates:
            draft = st.session_state["profile_draft"]
            for k, v in updates.items():
                draft[k] = v
                if k == "education_status":
                    if v == "Enrolled / Studying":
                        draft["is_student"] = True
                    elif v == "Not Enrolled":
                        draft["is_student"] = False
            merged_payload = build_profile_payload_from_draft(draft)
            st.session_state["submitted_profile_payload"] = merged_payload
            try:
                central_only = bool(st.session_state.get("submitted_central_only", draft.get("central_only", False)))
                st.session_state["discovery_results"] = client.discover_schemes(
                    profile=merged_payload,
                    central_only=central_only,
                )
            except BackendAPIError:
                pass
            st.rerun()

    render_scheme_detail_view(
        detail,
        on_back=close_scheme_check,
        on_ask_scheme=ask_about_scheme,
        check_result=check_res,
    )
    render_footer()
    st.stop()


# -----------------------------------------------------------------------------
# Stage 1: Discovery-First Minimal Profile & Categorized Results
# -----------------------------------------------------------------------------
render_page_header(
    "STEP 01 · DISCOVERY FIRST",
    "Find relevant schemes",
    "Start with just your State of residence. Optional fields refine your matches without blocking discovery.",
)

profile_payload, central_only, submitted = render_profile_form()

if submitted and profile_payload is not None:
    with st.spinner("Discovering schemes matching your profile..."):
        try:
            response = client.discover_schemes(profile=profile_payload, central_only=central_only)
            st.session_state["submitted_profile_payload"] = profile_payload
            st.session_state["submitted_central_only"] = central_only
            st.session_state["discovery_results"] = response
        except BackendAPIError as exc:
            st.error(str(exc), icon=":material/error:")

discovery = st.session_state.get("discovery_results")

if discovery:
    st.markdown("### Scheme discovery results")
    st.caption(discovery.get("disclaimer", ""))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Matches Your Profile", discovery.get("matches_count", 0))
    c2.metric("May Apply (Need Details)", discovery.get("may_apply_count", 0))
    c3.metric("Not Eligible", discovery.get("not_eligible_count", 0))
    c4.metric("Unable to Assess", discovery.get("unable_count", 0))

    f1, f2 = st.columns(2)
    all_items = (
        discovery.get("matches", [])
        + discovery.get("may_apply", [])
        + discovery.get("not_eligible", [])
        + discovery.get("unable_to_assess", [])
    )
    with f1:
        sel_level = st.selectbox("Filter by Government level", ["All", "Central", "State"])
    with f2:
        sel_cat = st.selectbox(
            "Filter by Category",
            ["All"] + sorted({r["scheme_category"] for r in all_items}),
        )

    def _keep(item: dict) -> bool:
        return (sel_level == "All" or item["government_level"] == sel_level) and (
            sel_cat == "All" or item["scheme_category"] == sel_cat
        )

    matches = [x for x in discovery.get("matches", []) if _keep(x)]
    may_apply = [x for x in discovery.get("may_apply", []) if _keep(x)]
    not_eligible = [x for x in discovery.get("not_eligible", []) if _keep(x)]
    unable = [x for x in discovery.get("unable_to_assess", []) if _keep(x)]

    if matches:
        st.markdown("#### :material/check_circle: Matches Your Profile")
        st.caption(
            "All currently checked mandatory criteria pass. Click 'Check Eligibility' to verify documents and institutional conditions."
        )
        for item in matches:
            render_discovery_card(item, on_check_eligibility=open_scheme_check)

    if may_apply:
        st.markdown("#### :material/help: May Apply — More Details Needed")
        st.caption(
            "No rules failed based on your current inputs. Click 'Check Eligibility' on any scheme below to answer its missing questions."
        )
        for item in may_apply:
            render_discovery_card(item, on_check_eligibility=open_scheme_check)

    if not matches and not may_apply:
        st.info("No matching or potentially eligible schemes match the selected category/level filter.")

    if not_eligible:
        with st.expander(f"Not Eligible / Does Not Match ({len(not_eligible)})", expanded=False):
            st.caption("Collapsed automatically because at least one verified mandatory criterion failed.")
            for item in not_eligible:
                render_discovery_card(item, on_check_eligibility=open_scheme_check)

    if unable:
        with st.expander(f"Unable to Assess ({len(unable)})", expanded=False):
            st.caption("Official structured criteria are incomplete or unverified for these entries.")
            for item in unable:
                render_discovery_card(item, on_check_eligibility=open_scheme_check)
else:
    st.markdown("### Browse active verified schemes")
    st.caption(
        "Click **Discover Relevant Schemes** above to filter by eligibility, or inspect any scheme directly below."
    )
    try:
        all_schemes = client.list_schemes()
    except BackendAPIError as exc:
        st.error(str(exc), icon=":material/error:")
        all_schemes = []

    if all_schemes:
        f1, f2, f3 = st.columns(3)
        with f1:
            browse_level = st.selectbox("Filter by level", ["All", "Central", "State"])
        with f2:
            browse_cat = st.selectbox(
                "Filter by category",
                ["All"] + sorted({s["scheme_category"] for s in all_schemes}),
            )
        with f3:
            browse_search = st.text_input("Search by name or department", placeholder="e.g., AICTE, CSSS, ST")

        shown = [
            s
            for s in all_schemes
            if (browse_level == "All" or s["government_level"] == browse_level)
            and (browse_cat == "All" or s["scheme_category"] == browse_cat)
            and (
                not browse_search.strip()
                or browse_search.strip().lower() in s["scheme_name"].lower()
                or browse_search.strip().lower() in s["responsible_department"].lower()
                or browse_search.strip().lower() in s["short_purpose"].lower()
            )
        ]

        st.caption(f"Showing {len(shown)} of {len(all_schemes)} verified active schemes.")
        for sch in shown:
            with st.container(border=True):
                st.markdown(f"#### {sch['scheme_name']}")
                st.markdown(
                    f":blue-badge[{sch['government_level']} · {sch['state']}] "
                    f":gray-badge[{sch['scheme_category']}] "
                    f"· **{sch['responsible_department']}**"
                )
                st.write(sch["short_purpose"])
                st.caption(f"**Benefits:** {sch['benefits_summary']}")
                with st.container(horizontal=True, wrap=True, horizontal_alignment="distribute"):
                    st.link_button("Official source", sch["official_source_url"], icon=":material/open_in_new:")
                    if st.button(
                        "Check Eligibility",
                        key=f"browse_det_{sch['scheme_id']}",
                        icon=":material/fact_check:",
                    ):
                        open_scheme_check(sch["scheme_id"])

render_footer()
