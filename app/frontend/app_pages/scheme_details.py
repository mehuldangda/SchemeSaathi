"""Scheme Details & Document Checklist page."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.scheme_cards import render_disclaimer_banner

st.title("Scheme details & document checklist", icon=":material/description:")
render_disclaimer_banner()

client = get_api_client()

try:
    schemes = client.list_schemes()
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    schemes = []

if not schemes:
    st.warning("No schemes are currently available from the backend.")
    st.stop()

id_to_label = {s["scheme_id"]: f"{s['scheme_name']} ({s['government_level']})" for s in schemes}
scheme_ids = list(id_to_label.keys())

preselected = st.session_state.get("selected_scheme_id")
default_idx = scheme_ids.index(preselected) if preselected in scheme_ids else 0

selected_id = st.selectbox(
    "Select a scheme to inspect",
    scheme_ids,
    index=default_idx,
    format_func=lambda sid: id_to_label[sid],
)
st.session_state["selected_scheme_id"] = selected_id

try:
    detail = client.get_scheme(selected_id)
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    st.stop()

with st.container(border=True):
    st.markdown(f"## {detail['scheme_name']}")
    ver_color = (
        "green"
        if detail["verification_status"] == "verified"
        else ("orange" if detail["verification_status"] == "partially_verified" else "gray")
    )
    st.markdown(
        f":blue-badge[{detail['government_level']} — {detail['state']}] "
        f":gray-badge[{detail['scheme_category']}] "
        f":{ver_color}-badge[Verification: {detail['verification_status']}]"
    )
    st.write(detail["overview"])

    c1, c2, c3 = st.columns(3)
    c1.markdown(f"**Department:** {detail['responsible_department']}")
    c2.markdown(f"**Last verified:** {detail['date_last_verified']}")
    c3.markdown(f"**Period / Academic year:** {detail.get('academic_year_or_period') or 'Not specified'}")

    with st.container(horizontal=True):
        st.link_button("Official guidelines / source", detail["official_source_url"], icon=":material/open_in_new:")
        if detail.get("application_portal_url"):
            st.link_button(
                "Official application portal",
                detail["application_portal_url"],
                icon=":material/launch:",
            )
        if st.button("Ask SchemeSaathi about this scheme", type="primary", icon=":material/forum:"):
            st.session_state["chat_scheme_filter"] = detail["scheme_id"]
            st.switch_page("app_pages/ask_assistant.py")

col_left, col_right = st.columns(2)

with col_left:
    with st.container(border=True):
        st.markdown("### :material/payments: Purpose & benefits")
        st.write(f"**Purpose:** {detail['short_purpose']}")
        st.write(f"**Benefits:** {detail['benefits_summary']}")
        st.write(f"**Deadlines:** {detail.get('deadlines_text') or 'Not confirmed in indexed guidelines; check the official portal.'}")

    with st.container(border=True):
        st.markdown("### :material/checklist: Eligibility conditions")
        for cond in detail.get("eligibility_summary", []):
            st.markdown(f"- {cond}")

with col_right:
    with st.container(border=True):
        st.markdown("### :material/folder_open: Document checklist")
        docs = detail.get("documents_checklist", [])
        req_docs = [d for d in docs if d["requirement_type"] == "officially_required"]
        cond_docs = [d for d in docs if d["requirement_type"] == "conditional"]
        unconf_docs = [d for d in docs if d["requirement_type"] == "unconfirmed"]

        if req_docs:
            st.markdown("**Officially required documents**")
            for d in req_docs:
                st.checkbox(
                    f"{d['name']}" + (f" — {d['notes']}" if d.get("notes") else ""),
                    key=f"chk_req_{selected_id}_{d['name']}",
                )
        if cond_docs:
            st.markdown("**May be required (conditional on applicant circumstances)**")
            for d in cond_docs:
                st.checkbox(
                    f"{d['name']}" + (f" — {d['notes']}" if d.get("notes") else ""),
                    key=f"chk_cond_{selected_id}_{d['name']}",
                )
        if unconf_docs:
            st.markdown("**Not confirmed by available source (verify on portal)**")
            for d in unconf_docs:
                st.caption(f"• {d['name']}: {d.get('notes', '')}")
        if not docs:
            st.caption("No document checklist verified in the available source.")

    with st.container(border=True):
        st.markdown("### :material/route: Application steps")
        for idx, step in enumerate(detail.get("application_steps", []), start=1):
            st.markdown(f"{idx}. {step}")

with st.container(border=True):
    st.markdown("### :material/verified: Official source documents & provenance")
    for sdoc in detail.get("source_documents", []):
        st.markdown(
            f"- **{sdoc['source_document_name']}** (`{sdoc['source_type']}`) · "
            f"Verified: `{sdoc['date_last_verified']}` · "
            f"[Official link]({sdoc['official_source_url']})"
        )
        if sdoc.get("source_notes"):
            st.caption(sdoc["source_notes"])
    if detail.get("limitations_or_notes"):
        st.info(detail["limitations_or_notes"], icon=":material/info:")
