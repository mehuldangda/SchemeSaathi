"""Compare Schemes page: side-by-side comparison of 2 to 4 verified schemes."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.scheme_cards import render_disclaimer_banner

st.title("Compare schemes", icon=":material/compare_arrows:")
render_disclaimer_banner()

client = get_api_client()

try:
    schemes = client.list_schemes()
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    schemes = []

if len(schemes) < 2:
    st.info("At least two schemes must be loaded in the backend to compare.")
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
    st.stop()

try:
    comparison = client.compare_schemes(selected_ids)
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/error:")
    st.stop()

compared = comparison.get("schemes", [])
st.caption(comparison.get("disclaimer", ""))

rows = {
    "Field": [
        "Government level",
        "State / scope",
        "Category",
        "Department",
        "Verification status",
        "Purpose",
        "Benefits",
        "Key eligibility conditions",
        "Required documents",
        "Application process",
        "Deadlines (if verified)",
        "Official source URL",
    ]
}

for sch in compared:
    req_docs = [
        d["name"] + (" (Conditional)" if d["requirement_type"] == "conditional" else "")
        for d in sch.get("documents_checklist", [])
        if d["requirement_type"] != "unconfirmed"
    ]
    rows[sch["scheme_name"]] = [
        sch["government_level"],
        sch["state"],
        sch["scheme_category"],
        sch["responsible_department"],
        sch["verification_status"],
        sch["short_purpose"],
        sch["benefits_summary"],
        " | ".join(sch.get("eligibility_summary", [])) or "Refer to official portal",
        ", ".join(req_docs) or "Not specified in available source",
        " -> ".join(sch.get("application_steps", [])) or "Refer to official portal",
        sch.get("deadlines_text") or "Not confirmed in indexed guidelines",
        sch["official_source_url"],
    ]

df = pd.DataFrame(rows)
st.dataframe(df, hide_index=True, width="stretch")

cols = st.columns(len(compared))
for col, sch in zip(cols, compared):
    with col:
        with st.container(border=True):
            st.markdown(f"**{sch['scheme_name']}**")
            st.link_button("Official source", sch["official_source_url"], icon=":material/open_in_new:")
            if st.button("Open full details", key=f"cmp_det_{sch['scheme_id']}"):
                st.session_state["selected_scheme_id"] = sch["scheme_id"]
                st.switch_page("app_pages/scheme_details.py")
