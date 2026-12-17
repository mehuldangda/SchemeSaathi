"""Find Schemes page: simplified profile entry, deterministic matches, and inline details."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.layout import render_footer, render_page_header
from app.frontend.components.profile_form import render_profile_form
from app.frontend.components.scheme_cards import (
    render_eligibility_result_card,
    render_scheme_detail_view,
)

client = get_api_client()


def open_scheme_details(scheme_id: str) -> None:
    st.session_state["selected_scheme_id"] = scheme_id
    st.rerun()


def close_scheme_details() -> None:
    st.session_state["selected_scheme_id"] = None
    st.rerun()


def ask_about_scheme(scheme_id: str) -> None:
    st.session_state["chat_scheme_filter"] = scheme_id
    st.switch_page("app_pages/ask_assistant.py")


# Inline Scheme Details View when a user clicks "View details & checklist"
selected_id = st.session_state.get("selected_scheme_id")
if selected_id:
    render_page_header(
        "SCHEME DETAILS & CHECKLIST",
        "Official guidelines & required documents",
        "Review verified benefits, eligibility criteria, application steps, and document checklists.",
    )
    try:
        detail = client.get_scheme(selected_id)
        render_scheme_detail_view(
            detail,
            on_back=close_scheme_details,
            on_ask_scheme=ask_about_scheme,
        )
    except BackendAPIError as exc:
        st.error(str(exc), icon=":material/error:")
        if st.button("Back to schemes", icon=":material/arrow_back:"):
            close_scheme_details()
    render_footer()
    st.stop()

# Default Find Schemes View
render_page_header(
    "STEP 01 · PROFILE & ELIGIBILITY",
    "Find relevant schemes",
    "Fill in what you know—any field left blank or 'Prefer not to say' is marked UNKNOWN rather than assumed.",
)

profile_payload, submitted = render_profile_form()

if submitted and profile_payload is not None:
    with st.spinner("Evaluating structured eligibility rules..."):
        try:
            response = client.evaluate_eligibility(profile=profile_payload)
            st.session_state["submitted_profile_payload"] = profile_payload
            st.session_state["evaluated_results"] = response
        except BackendAPIError as exc:
            st.error(str(exc), icon=":material/error:")

evaluated = st.session_state.get("evaluated_results")

if evaluated:
    results = evaluated.get("results", [])
    st.markdown("### Your eligibility results")
    st.caption(evaluated.get("disclaimer", ""))

    eligible_cnt = sum(1 for r in results if r["outcome"] == "Eligible based on available criteria")
    potential_cnt = sum(1 for r in results if r["outcome"] == "Potentially eligible / More information needed")
    not_elig_cnt = sum(1 for r in results if r["outcome"] == "Not eligible based on stated criteria")
    unknown_cnt = sum(1 for r in results if r["outcome"] == "Unable to determine")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Eligible (available criteria)", eligible_cnt)
    c2.metric("More info needed", potential_cnt)
    c3.metric("Not eligible", not_elig_cnt)
    c4.metric("Unable to determine", unknown_cnt)

    f1, f2, f3, f4 = st.columns(4)
    levels = ["All", "Central", "State"]
    states = ["All"] + sorted({r["state"] for r in results})
    categories = ["All"] + sorted({r["scheme_category"] for r in results})
    outcomes = [
        "All",
        "Eligible based on available criteria",
        "Potentially eligible / More information needed",
        "Not eligible based on stated criteria",
        "Unable to determine",
    ]

    with f1:
        sel_level = st.selectbox("Government level", levels)
    with f2:
        sel_state = st.selectbox("Scope / State", states)
    with f3:
        sel_cat = st.selectbox("Category", categories)
    with f4:
        sel_outcome = st.selectbox("Eligibility status", outcomes)

    filtered = [
        r
        for r in results
        if (sel_level == "All" or r["government_level"] == sel_level)
        and (sel_state == "All" or r["state"] == sel_state)
        and (sel_cat == "All" or r["scheme_category"] == sel_cat)
        and (sel_outcome == "All" or r["outcome"] == sel_outcome)
    ]

    if not filtered:
        st.info("No schemes match the selected filters. Try broadening one of the filter dropdowns.")
    else:
        st.caption(f"Showing {len(filtered)} of {len(results)} evaluated schemes.")
        for res in filtered:
            render_eligibility_result_card(res, on_select_details=open_scheme_details)
else:
    st.markdown("### Browse verified schemes")
    st.caption(
        "Submit your profile above to evaluate PASS / FAIL / UNKNOWN eligibility, or browse the active verified schemes below."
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
            browse_search = st.text_input("Search by name or department", placeholder="e.g., AICTE, CSSS, SC")

        shown = [
            s
            for s in all_schemes
            if (browse_level == "All" or s["government_level"] == browse_level)
            and (browse_cat == "All" or s["scheme_category"] == browse_cat)
            and (
                not browse_search.strip()
                or browse_search.strip().lower()
                in (s["scheme_name"] + " " + s["short_purpose"] + " " + s["responsible_department"]).lower()
            )
        ]
        st.caption(f"Showing {len(shown)} of {len(all_schemes)} verified schemes.")
        for s in shown:
            with st.container(border=True):
                st.markdown(f"#### {s['scheme_name']}")
                st.markdown(
                    f":blue-badge[{s['government_level']} · {s['state']}] "
                    f":gray-badge[{s['scheme_category']}] · **{s['responsible_department']}**"
                )
                st.write(s["short_purpose"])
                with st.container(horizontal=True, horizontal_alignment="distribute"):
                    st.link_button("Official source", s["official_source_url"], icon=":material/open_in_new:")
                    if st.button(
                        "View details & checklist",
                        key=f"browse_det_{s['scheme_id']}",
                        icon=":material/description:",
                    ):
                        open_scheme_details(s["scheme_id"])

render_footer()
