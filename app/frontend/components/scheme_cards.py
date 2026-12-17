"""Reusable display components for Discovery results, Follow-Up details, and RAG citations."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

DISCOVERY_BADGE_META = {
    "Matches Your Profile": ("green", ":material/check_circle:"),
    "May Apply — More Details Needed": ("orange", ":material/help:"),
    "Not Eligible / Does Not Match": ("red", ":material/cancel:"),
    "Unable to Assess": ("gray", ":material/info:"),
}

OUTCOME_BADGE_META = {
    "Eligible based on available criteria": ("green", ":material/check_circle:"),
    "Potentially eligible / More information needed": ("orange", ":material/help:"),
    "Not eligible based on stated criteria": ("red", ":material/cancel:"),
    "Unable to determine": ("gray", ":material/info:"),
}

FRIENDLY_FIELD_NAMES = {
    "state": "State of domicile",
    "age": "Age",
    "social_category": "Social category",
    "annual_family_income": "Annual family income",
    "education_status": "Student / enrollment status",
    "education_level": "Course / education level",
    "gender": "Gender",
    "previous_exam_percentage": "Qualifying exam %",
    "has_disability": "Disability status (>=40%)",
    "disability_percentage": "Disability %",
    "is_orphan_or_single_parent_child": "Orphan / PM CARES / Shaheed ward",
    "is_ward_of_beedi_cine_mine_worker": "Beedi / Cine / Mine worker ward",
}


def render_outcome_badge(outcome: str) -> None:
    color, icon = DISCOVERY_BADGE_META.get(
        outcome, OUTCOME_BADGE_META.get(outcome, ("gray", ":material/info:"))
    )
    st.badge(outcome, icon=icon, color=color)


def _status_pill_html(status: str) -> str:
    cls_map = {
        "PASS": "ss-status-pass",
        "FAIL": "ss-status-fail",
        "UNKNOWN": "ss-status-unknown",
    }
    cls = cls_map.get(status, "ss-status-unknown")
    return f'<span class="ss-status-pill {cls}">{html.escape(status)}</span>'


def render_condition_table(conditions: list[dict[str, Any]]) -> None:
    """Render deterministic PASS/FAIL/UNKNOWN breakdown as a wrapped responsive HTML table."""
    if not conditions:
        return
    row_html = []
    for c in conditions:
        user_val = "Not provided" if c["user_value"] is None else str(c["user_value"])
        row_html.append(
            "<tr>"
            f"<td><strong>{html.escape(str(c['condition_label']))}</strong></td>"
            f"<td>{_status_pill_html(str(c['status']))}</td>"
            f"<td>{html.escape(user_val)}</td>"
            f"<td>{html.escape(str(c['required_condition']))}</td>"
            f"<td>{html.escape(str(c['explanation']))}</td>"
            f"<td><code>{html.escape(str(c['source_reference']))}</code></td>"
            "</tr>"
        )
    st.html(
        "<div class='ss-table-wrap'>"
        "<table class='ss-table'>"
        "<thead><tr>"
        "<th>Condition</th><th>Status</th><th>Your Value</th>"
        "<th>Required</th><th>Explanation</th><th>Source Ref</th>"
        "</tr></thead>"
        f"<tbody>{''.join(row_html)}</tbody>"
        "</table></div>"
    )


def render_discovery_card(item: dict[str, Any], on_check_eligibility: Any = None) -> None:
    """Render one categorized Discovery-First card with Check Eligibility action."""
    bucket = item["discovery_bucket"]
    elig = item["eligibility_result"]

    with st.container(border=True):
        render_outcome_badge(bucket)
        st.markdown(f"### {item['scheme_name']}")
        st.markdown(
            f":blue-badge[{item['government_level']} · {item['state']}] "
            f":gray-badge[{item['scheme_category']}] "
            f"· **{item['responsible_department']}**"
        )
        st.write(item["short_purpose"])
        st.caption(f"**Benefit:** {item['benefits_summary']}")

        missing_fields = item.get("missing_fields", [])
        if bucket == "May Apply — More Details Needed" and missing_fields:
            friendly = [FRIENDLY_FIELD_NAMES.get(f, f) for f in missing_fields]
            st.info(
                f"**Missing details needed to confirm:** {', '.join(friendly)}",
                icon=":material/help_outline:",
            )
        elif bucket == "Matches Your Profile":
            st.caption(
                f"Preliminary match ({elig['passed_count']} PASS, 0 FAIL). "
                "Always verify institution-level criteria and documents before applying."
            )
        elif bucket == "Not Eligible / Does Not Match":
            st.caption(f"**Reason:** {item['summary_reason']}")
        else:
            st.caption(item["summary_reason"])

        conditions = elig.get("conditions", [])
        if conditions:
            with st.expander("View rule-by-rule condition breakdown", icon=":material/rule:"):
                render_condition_table(conditions)

        with st.container(horizontal=True, wrap=True, horizontal_alignment="distribute"):
            st.link_button(
                "Official source",
                item["official_source_url"],
                icon=":material/open_in_new:",
            )
            if on_check_eligibility is not None:
                btn_text = "Check Eligibility" if bucket != "Not Eligible / Does Not Match" else "View Details"
                if st.button(
                    btn_text,
                    key=f"check_btn_{item['scheme_id']}",
                    type="primary" if bucket == "May Apply — More Details Needed" else "secondary",
                    icon=":material/fact_check:",
                ):
                    on_check_eligibility(item["scheme_id"])


def render_scheme_detail_view(
    detail: dict[str, Any],
    on_back: Any = None,
    on_ask_scheme: Any = None,
    check_result: dict[str, Any] | None = None,
) -> None:
    """Render full scheme details, deterministic condition table, checklist, and provenance."""
    if on_back is not None:
        if st.button("Back to discovery results", icon=":material/arrow_back:"):
            on_back()

    with st.container(border=True):
        if check_result is not None:
            elig = check_result["eligibility_result"]
            render_outcome_badge(check_result["discovery_bucket"])
            st.markdown(f"## {detail['scheme_name']}")
            st.caption(
                f"{elig['summary_reason']} "
                f"(Checks: **{elig['passed_count']} PASS**, **{elig['failed_count']} FAIL**, **{elig['unknown_count']} UNKNOWN**)"
            )
        else:
            st.markdown(f"## {detail['scheme_name']}")

        st.markdown(
            f":blue-badge[{detail['government_level']} — {detail['state']}] "
            f":gray-badge[{detail['scheme_category']}] "
            f":green-badge[Verified: {detail['date_last_verified']}]"
        )
        st.write(detail["overview"])

        c1, c2 = st.columns(2)
        c1.markdown(f"**Department:** {detail['responsible_department']}")
        c2.markdown(f"**Period / Academic year:** {detail.get('academic_year_or_period') or 'Not specified'}")

        if detail.get("limitations_or_notes"):
            st.warning(
                f"**Official verification & institutional requirements:** {detail['limitations_or_notes']}",
                icon=":material/verified:",
            )

        with st.container(horizontal=True, wrap=True):
            st.link_button("Official guidelines PDF", detail["official_source_url"], icon=":material/open_in_new:")
            if detail.get("application_portal_url"):
                st.link_button(
                    "Application portal",
                    detail["application_portal_url"],
                    icon=":material/launch:",
                )
            if on_ask_scheme is not None:
                if st.button("Ask SchemeSaathi about this scheme", type="primary", icon=":material/forum:"):
                    on_ask_scheme(detail["scheme_id"])

    if check_result is not None and check_result["eligibility_result"].get("conditions"):
        with st.container(border=True):
            st.markdown("#### :material/rule: Deterministic rule evaluation breakdown")
            st.caption(check_result.get("disclaimer", ""))
            render_condition_table(check_result["eligibility_result"]["conditions"])

    col_left, col_right = st.columns(2)

    with col_left:
        with st.container(border=True):
            st.markdown("#### :material/payments: Purpose & benefits")
            st.write(f"**Purpose:** {detail['short_purpose']}")
            st.write(f"**Benefits:** {detail['benefits_summary']}")
            st.write(
                f"**Deadlines:** {detail.get('deadlines_text') or 'Not confirmed in indexed guidelines; verify on the official portal.'}"
            )

        with st.container(border=True):
            st.markdown("#### :material/checklist: Eligibility conditions")
            for cond in detail.get("eligibility_summary", []):
                st.markdown(f"- {cond}")

    with col_right:
        with st.container(border=True):
            st.markdown("#### :material/folder_open: Document checklist")
            docs = detail.get("documents_checklist", [])
            req_docs = [d for d in docs if d["requirement_type"] == "officially_required"]
            cond_docs = [d for d in docs if d["requirement_type"] == "conditional"]
            unconf_docs = [d for d in docs if d["requirement_type"] == "unconfirmed"]

            scheme_id = detail["scheme_id"]
            if req_docs:
                st.markdown("**Officially required**")
                for d in req_docs:
                    st.checkbox(
                        f"{d['name']}" + (f" — {d['notes']}" if d.get("notes") else ""),
                        key=f"chk_req_{scheme_id}_{d['name']}",
                    )
            if cond_docs:
                st.markdown("**Conditional (depends on applicant profile)**")
                for d in cond_docs:
                    st.checkbox(
                        f"{d['name']}" + (f" — {d['notes']}" if d.get("notes") else ""),
                        key=f"chk_cond_{scheme_id}_{d['name']}",
                    )
            if unconf_docs:
                st.markdown("**Not confirmed in available source**")
                for d in unconf_docs:
                    st.caption(f"• {d['name']}: {d.get('notes', '')}")
            if not docs:
                st.caption("No document checklist verified in the available source.")

        with st.container(border=True):
            st.markdown("#### :material/route: Application steps")
            for idx, step in enumerate(detail.get("application_steps", []), start=1):
                st.markdown(f"{idx}. {step}")

    with st.container(border=True):
        st.markdown("#### :material/verified: Official source documents")
        for sdoc in detail.get("source_documents", []):
            st.markdown(
                f"- **{sdoc['source_document_name']}** (`{sdoc['source_type']}`) · "
                f"Verified: `{sdoc['date_last_verified']}` · "
                f"[Open PDF]({sdoc['official_source_url']})"
            )
            if sdoc.get("source_notes"):
                st.caption(sdoc["source_notes"])


def render_citations(citations: list[dict[str, Any]]) -> None:
    """Render genuine source citations returned by the RAG backend."""
    if not citations:
        return
    with st.expander(f"Official sources & citations ({len(citations)})", icon=":material/menu_book:"):
        for idx, cit in enumerate(citations, start=1):
            loc = (
                f"Page {cit['page_number']}"
                if cit.get("page_number") is not None
                else f"Section: {cit.get('section') or 'Official Document'}"
            )
            st.markdown(
                f"**[Source {idx}] {cit['scheme_name']}** — *{cit['source_document']}* ({loc})"
            )
            st.caption(f"Excerpt: \"{cit['excerpt']}\"")
            st.markdown(f"[Open official PDF]({cit['official_source_url']})")
