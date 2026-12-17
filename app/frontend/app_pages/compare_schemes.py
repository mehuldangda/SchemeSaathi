"""Compare Schemes page: side-by-side comparison of 2 to 4 verified schemes."""

from __future__ import annotations

import html

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.layout import render_footer, render_page_header

render_page_header(
    "STEP 03 · SIDE-BY-SIDE COMPARISON",
    "Compare schemes",
    "Select 2 to 4 verified schemes to compare benefits, eligibility conditions, required documents, and application steps.",
)

client = get_api_client()

try:
    schemes = client.list_schemes()
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    schemes = []

if len(schemes) < 2:
    st.info("At least two schemes must be loaded in the backend to compare.")
    render_footer()
    st.stop()

id_to_name = {s["scheme_id"]: f"{s['scheme_name']} ({s['government_level']})" for s in schemes}
all_ids = list(id_to_name.keys())

selected_ids = st.multiselect(
    "Select 2 to 4 schemes to compare",
    options=all_ids,
    default=all_ids[:2],
    max_selections=4,
    format_func=lambda sid: id_to_name[sid],
)

if len(selected_ids) < 2:
    st.info("Select at least 2 schemes above to generate a side-by-side comparison.")
    render_footer()
    st.stop()

try:
    comparison = client.compare_schemes(selected_ids)
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    render_footer()
    st.stop()

compared = comparison.get("schemes", [])
st.caption(comparison.get("disclaimer", ""))

field_labels = [
    ("Government level", lambda s: s["government_level"]),
    ("State / scope", lambda s: s["state"]),
    ("Category", lambda s: s["scheme_category"]),
    ("Department", lambda s: s["responsible_department"]),
    ("Last verified", lambda s: s["date_last_verified"]),
    ("Purpose", lambda s: s["short_purpose"]),
    ("Benefits", lambda s: s["benefits_summary"]),
    (
        "Key eligibility conditions",
        lambda s: " • ".join(s.get("eligibility_summary", [])) or "Refer to official portal",
    ),
    (
        "Required documents",
        lambda s: ", ".join(
            d["name"] + (" (Conditional)" if d["requirement_type"] == "conditional" else "")
            for d in s.get("documents_checklist", [])
            if d["requirement_type"] != "unconfirmed"
        )
        or "Not specified in available source",
    ),
    (
        "Application process",
        lambda s: " -> ".join(s.get("application_steps", [])) or "Refer to official portal",
    ),
    (
        "Deadlines (if verified)",
        lambda s: s.get("deadlines_text") or "Not confirmed in indexed guidelines",
    ),
]

header_cells = "<th>Field</th>" + "".join(
    f"<th>{html.escape(sch['scheme_name'])}</th>" for sch in compared
)

body_rows = []
for label, getter in field_labels:
    tds = "".join(f"<td>{html.escape(str(getter(sch)))}</td>" for sch in compared)
    body_rows.append(f"<tr><td class='ss-field-col'>{html.escape(label)}</td>{tds}</tr>")

url_tds = "".join(
    f"<td><a href='{html.escape(sch['official_source_url'])}' target='_blank' rel='noopener noreferrer'>Official source</a></td>"
    for sch in compared
)
body_rows.append(f"<tr><td class='ss-field-col'>Official source URL</td>{url_tds}</tr>")

st.html(
    "<div class='ss-table-wrap'>"
    "<table class='ss-table'>"
    f"<thead><tr>{header_cells}</tr></thead>"
    f"<tbody>{''.join(body_rows)}</tbody>"
    "</table></div>"
)

cols = st.columns(len(compared))
for col, sch in zip(cols, compared):
    with col:
        with st.container(border=True, height="stretch"):
            st.markdown(f"**{sch['scheme_name']}**")
            with st.container(horizontal=True, wrap=True):
                st.link_button("Official PDF", sch["official_source_url"], icon=":material/open_in_new:")
                if st.button("View checklist", key=f"cmp_det_{sch['scheme_id']}", icon=":material/description:"):
                    st.session_state["selected_scheme_id"] = sch["scheme_id"]
                    st.switch_page("app_pages/find_schemes.py")

render_footer()
