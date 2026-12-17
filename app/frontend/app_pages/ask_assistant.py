"""Ask SchemeSaathi: Document-grounded RAG assistant page."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.scheme_cards import render_citations, render_disclaimer_banner

st.title("Ask SchemeSaathi", icon=":material/forum:")
st.caption("Evidence-grounded Q&A assistant backed by Sentence Transformers, FAISS, and Gemini API.")
render_disclaimer_banner()

client = get_api_client()

try:
    health = client.health()
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/cloud_off:")
    health = None

if health and not health.get("gemini_configured"):
    st.warning(
        "GEMINI_API_KEY is not configured on the backend. Semantic document retrieval still runs and "
        "shows genuine official citations, while AI answer synthesis is paused until a key is added to `.env`.",
        icon=":material/key_off:",
    )

try:
    schemes = client.list_schemes()
except BackendAPIError:
    schemes = []

scheme_options = {"__ALL__": "All verified schemes (Central & Rajasthan)"}
for s in schemes:
    scheme_options[s["scheme_id"]] = f"{s['scheme_name']} ({s['government_level']})"

preselected_scheme = st.session_state.get("chat_scheme_filter") or "__ALL__"
if preselected_scheme not in scheme_options:
    preselected_scheme = "__ALL__"

c1, c2, c3 = st.columns([3, 1, 1])
with c1:
    chosen_scheme_key = st.selectbox(
        "Focus on a specific scheme (optional)",
        list(scheme_options.keys()),
        index=list(scheme_options.keys()).index(preselected_scheme),
        format_func=lambda k: scheme_options[k],
    )
    st.session_state["chat_scheme_filter"] = None if chosen_scheme_key == "__ALL__" else chosen_scheme_key

with c2:
    gov_scope = st.selectbox("Level filter", ["All", "Central", "State"])
with c3:
    st.space("small")
    if st.button("Clear chat", icon=":material/delete_sweep:", width="stretch"):
        st.session_state["chat_messages"] = []
        st.rerun()

# Render existing conversation
for msg in st.session_state["chat_messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("notice"):
            st.caption(msg["notice"])
        if msg.get("citations"):
            render_citations(msg["citations"])

SUGGESTIONS = {
    ":material/help: What is the income limit for PM-USP CSSS?": "What is the annual parental income limit and eligibility for PM-USP CSSS?",
    ":material/school: Ambedkar DBT Voucher benefits?": "Who can apply for Rajasthan Ambedkar DBT Voucher Yojana and what financial assistance is provided?",
    ":material/folder_open: Documents for AICTE Pragati?": "What documents are required for the AICTE Pragati Scholarship for Girl Students?",
    ":material/translate: अनुप्रति कोचिंग योजना क्या है?": "मुख्यमंत्री अनुप्रति कोचिंग योजना के लिए पात्रता और लाभ क्या हैं?",
}

queued_prompt: str | None = None
if not st.session_state["chat_messages"]:
    selected_pill = st.pills("Try asking", list(SUGGESTIONS.keys()), label_visibility="collapsed")
    if selected_pill:
        queued_prompt = SUGGESTIONS[selected_pill]

typed_prompt = st.chat_input(
    "Ask about eligibility, benefits, required documents, or application steps (English or Hindi)...",
    submit_mode="disable",
)
prompt = typed_prompt or queued_prompt

if prompt:
    history_payload = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state["chat_messages"][-6:]
    ]
    st.session_state["chat_messages"].append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Searching official scheme documents...", type="compact") as status:
            try:
                resp = client.ask_assistant(
                    question=prompt,
                    scheme_id=None if chosen_scheme_key == "__ALL__" else chosen_scheme_key,
                    government_level=None if gov_scope == "All" else gov_scope,
                    top_k=5,
                    history=history_payload,
                )
                status.update(label="Retrieved official evidence", state="complete")
            except BackendAPIError as exc:
                status.update(label="Backend error", state="error")
                st.error(str(exc), icon=":material/error:")
                st.stop()

        st.markdown(resp["answer"])
        if resp.get("notice"):
            st.caption(resp["notice"])
        render_citations(resp.get("citations", []))

    st.session_state["chat_messages"].append(
        {
            "role": "assistant",
            "content": resp["answer"],
            "citations": resp.get("citations", []),
            "notice": resp.get("notice"),
        }
    )
    if queued_prompt:
        st.rerun()
