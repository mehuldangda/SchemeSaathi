"""Landing page for SchemeSaathi."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.scheme_cards import render_disclaimer_banner

st.title("SchemeSaathi", icon=":material/account_balance:")
st.subheader("Discover Central & Rajasthan government schemes with deterministic eligibility checks and document-grounded AI explanations.")

render_disclaimer_banner()

client = get_api_client()
health_data: dict | None = None
try:
    health_data = client.health()
except BackendAPIError as exc:
    st.warning(str(exc), icon=":material/cloud_off:")

if health_data:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Verified schemes", health_data.get("schemes_loaded", 0))
    m2.metric("Indexed doc chunks", health_data.get("indexed_chunks", 0))
    m3.metric("Vector store", "Ready" if health_data.get("vector_store_ready") else "Not built")
    m4.metric(
        "Gemini AI",
        "Configured" if health_data.get("gemini_configured") else "Retrieval-only mode",
    )

with st.container(border=True):
    st.markdown("### What SchemeSaathi does")
    st.write(
        "Many citizens and students miss out on scholarships, coaching assistance, hostel support, and "
        "welfare schemes because official circulars are scattered across portals and written in dense legal language. "
        "SchemeSaathi brings verified Central Government and Rajasthan Government schemes into one structured workspace."
    )
    with st.container(horizontal=True):
        if st.button("Find Relevant Schemes", type="primary", icon=":material/person_search:"):
            st.switch_page("app_pages/find_schemes.py")
        if st.button("Ask SchemeSaathi", icon=":material/forum:"):
            st.switch_page("app_pages/ask_assistant.py")
        if st.button("Compare Schemes", icon=":material/compare_arrows:"):
            st.switch_page("app_pages/compare_schemes.py")

col_a, col_b, col_c = st.columns(3)

with col_a:
    with st.container(border=True):
        st.markdown("#### :material/groups: Who can use it")
        st.write(
            "School and college students, competitive exam aspirants, women, persons with disabilities, "
            "workers' wards, and families seeking Central or Rajasthan state support."
        )

with col_b:
    with st.container(border=True):
        st.markdown("#### :material/rule: Deterministic eligibility engine")
        st.write(
            "Your profile is evaluated by a strict rule engine (not an LLM) with PASS, FAIL, and UNKNOWN "
            "status per condition. Missing data never silently passes."
        )

with col_c:
    with st.container(border=True):
        st.markdown("#### :material/menu_book: Document-grounded AI")
        st.write(
            "Ask SchemeSaathi uses semantic search (Sentence Transformers + FAISS) over downloaded official "
            "PDFs and portal pages, citing exact documents and page numbers."
        )

st.info(
    "Important: All eligibility checks are preliminary and informational. Always confirm final "
    "deadlines, income ceilings, and document requirements with the responsible government department.",
    icon=":material/info:",
)
