"""Reusable display components for eligibility outcomes, condition tables, and citations."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

OUTCOME_BADGE_META = {
    "Eligible based on available criteria": ("green", ":material/check_circle:"),
    "Potentially eligible / More information needed": ("orange", ":material/help:"),
    "Not eligible based on stated criteria": ("red", ":material/cancel:"),
    "Unable to determine": ("gray", ":material/info:"),
}


def render_disclaimer_banner() -> None:
    """Display the mandatory independent-project disclaimer."""
    st.caption(
        ":material/verified_user: **Disclaimer:** SchemeSaathi is an independent educational project "
        "and is not an official government portal. Verify scheme details and final eligibility with the "
        "responsible government department."
    )


def render_outcome_badge(outcome: str) -> None:
    color, icon = OUTCOME_BADGE_META.get(outcome, ("gray", ":material/info:"))
    st.badge(outcome, icon=icon, color=color)


def render_eligibility_result_card(result: dict[str, Any], on_select_details: Any = None) -> None:
    """Render one scheme's deterministic eligibility outcome and condition-by-condition breakdown."""
    with st.container(border=True):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.markdown(f"### {result['scheme_name']}")
            render_outcome_badge(result["outcome"])

        st.markdown(
            f":blue-badge[{result['government_level']} ({result['state']})] "
            f":gray-badge[{result['scheme_category']}] "
            f"· **{result['responsible_department']}**"
        )
        st.write(result["short_purpose"])
        st.caption(result["summary_reason"])

        with st.container(horizontal=True):
            st.caption(
                f"Conditions: **{result['passed_count']} PASS** · "
                f"**{result['failed_count']} FAIL** · "
                f"**{result['unknown_count']} UNKNOWN**"
            )

        conditions = result.get("conditions", [])
        if conditions:
            with st.expander("View rule-by-rule condition breakdown", icon=":material/rule:"):
                rows = []
                for c in conditions:
                    rows.append(
                        {
                            "Condition": c["condition_label"],
                            "Status": c["status"],
                            "Your Value": "Not provided" if c["user_value"] is None else str(c["user_value"]),
                            "Required": c["required_condition"],
                            "Explanation": c["explanation"],
                            "Source Ref": c["source_reference"],
                        }
                    )
                st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

        with st.container(horizontal=True, horizontal_alignment="distribute"):
            st.link_button(
                "Official source",
                result["official_source_url"],
                icon=":material/open_in_new:",
            )
            if on_select_details is not None:
                if st.button(
                    "View scheme details & documents",
                    key=f"details_btn_{result['scheme_id']}",
                    icon=":material/description:",
                ):
                    on_select_details(result["scheme_id"])


def render_citations(citations: list[dict[str, Any]]) -> None:
    """Render genuine source citations returned by the RAG backend."""
    if not citations:
        return
    with st.expander(f"Official sources & citations ({len(citations)})", icon=":material/menu_book:"):
        for idx, cit in enumerate(citations, start=1):
            loc = (
                f"Page {cit['page_number']}"
                if cit.get("page_number") is not None
                else f"Section: {cit.get('section') or 'Official Webpage'}"
            )
            st.markdown(
                f"**[Source {idx}] {cit['scheme_name']}** — *{cit['source_document']}* ({loc})"
            )
            st.caption(f"Excerpt: \"{cit['excerpt']}\"")
            st.markdown(f"[Open official document]({cit['official_source_url']})")
