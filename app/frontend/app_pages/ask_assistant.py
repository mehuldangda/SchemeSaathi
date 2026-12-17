"""Ask SchemeSaathi: Document-grounded RAG assistant backed by FAISS and Groq."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.layout import render_footer, render_page_header
from app.frontend.components.scheme_cards import render_citations

FAQ_SUGGESTIONS: list[dict[str, str | None]] = [
    {
        "category": "Scholarships",
        "label": "Who can apply for the PM-USP Central Sector Scholarship?",
        "prompt": "Who can apply for the PM-USP Central Sector Scholarship?",
        "scheme_id": "central-pm-usp-csss",
    },
    {
        "category": "Eligibility",
        "label": "What are the eligibility conditions for the National Means-cum-Merit Scholarship?",
        "prompt": "What are the eligibility conditions for the National Means-cum-Merit Scholarship?",
        "scheme_id": "central-nmmss",
    },
    {
        "category": "Required Documents",
        "label": "What documents are required for the AICTE Pragati Scholarship?",
        "prompt": "What documents are required for the AICTE Pragati Scholarship?",
        "scheme_id": "central-aicte-pragati-degree",
    },
    {
        "category": "Eligibility",
        "label": "Who can apply for the AICTE Saksham Scholarship?",
        "prompt": "Who can apply for the AICTE Saksham Scholarship?",
        "scheme_id": "central-aicte-saksham-degree",
    },
    {
        "category": "Rajasthan Schemes",
        "label": "What is the eligibility criteria for the Rajasthan Post-Matric Scholarship for ST students?",
        "prompt": "What is the eligibility criteria for the Rajasthan Post-Matric Scholarship for ST students?",
        "scheme_id": "raj-pms-st",
    },
    {
        "category": "Application Process",
        "label": "How can a student apply for the Swami Vivekananda Scholarship for Academic Excellence?",
        "prompt": "How can a student apply for the Swami Vivekananda Scholarship for Academic Excellence?",
        "scheme_id": "raj-swami-vivekananda-scholarship",
    },
    {
        "category": "Central Schemes",
        "label": "What are the benefits mentioned in the PM-YASASVI scholarship guidelines?",
        "prompt": "What are the benefits mentioned in the PM-YASASVI scholarship guidelines?",
        "scheme_id": "central-pm-yasasvi-college-obc",
    },
    {
        "category": "Rajasthan Schemes",
        "label": "What is the application process for the available Rajasthan post-matric scholarships?",
        "prompt": "What is the application process for the available Rajasthan post-matric scholarships?",
        "scheme_id": "raj-pms-obc-ebc-dnt",
    },
    {
        "category": "Eligibility",
        "label": "Explain the income-related eligibility conditions in a selected scholarship (PM-USP CSSS).",
        "prompt": "Explain the income-related eligibility conditions in PM-USP CSSS.",
        "scheme_id": None,
    },
    {
        "category": "Central Schemes",
        "label": "Compare the eligibility requirements of AICTE Pragati and AICTE Saksham scholarships.",
        "prompt": "Compare the eligibility requirements of AICTE Pragati and AICTE Saksham scholarships.",
        "scheme_id": None,
    },
]

render_page_header(
    "STEP 03 · DOCUMENT-GROUNDED Q&A",
    "Ask SchemeSaathi",
    "Ask questions in English or Hindi. Answers are synthesized strictly from retrieved official PDFs via Groq with page citations.",
)

client = get_api_client()

try:
    health = client.health()
except BackendAPIError as exc:
    st.error(str(exc), icon=":material/cloud_off:")
    health = None

if health and not health.get("groq_configured"):
    st.warning(
        "GROQ_API_KEY is not configured on the backend. Semantic retrieval still returns official PDF "
        "passages and citations, while Groq AI synthesis is paused until a key is added to `.env`.",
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
        st.session_state["faq_pending_item"] = None
        st.session_state["faq_show_all"] = False
        st.rerun()

# Render existing conversation
for msg in st.session_state["chat_messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("notice"):
            st.caption(msg["notice"])
        if msg.get("citations"):
            render_citations(msg["citations"])


def _render_faq_grid() -> None:
    show_all = st.session_state.get("faq_show_all", False)
    visible = FAQ_SUGGESTIONS if show_all else FAQ_SUGGESTIONS[:6]
    cols = st.columns(2)
    for idx, item in enumerate(visible):
        with cols[idx % 2]:
            btn_text = f"[{item['category']}] {item['label']}"
            if st.button(
                btn_text,
                key=f"faq_chip_{idx}",
                width="stretch",
                icon=":material/chat_bubble_outline:",
            ):
                if not st.session_state.get("chat_in_flight"):
                    st.session_state["faq_pending_item"] = item
                    st.rerun()

    toggle_lbl = "Show fewer questions" if show_all else f"Show more questions ({len(FAQ_SUGGESTIONS) - 6} more)"
    if st.button(toggle_lbl, key="faq_toggle_more_btn", icon=":material/expand_more:"):
        st.session_state["faq_show_all"] = not show_all
        st.rerun()


if not st.session_state["chat_messages"]:
    st.markdown("#### Frequently Asked Questions / Try asking")
    st.caption(
        "Click any question below to run live FAISS retrieval over official PDFs and generate a cited Groq answer."
    )
    _render_faq_grid()
else:
    with st.expander("Frequently Asked Questions / Try another quick question", expanded=False):
        _render_faq_grid()

pending_faq = st.session_state.pop("faq_pending_item", None)
typed_prompt = st.chat_input(
    "Ask about eligibility, benefits, required documents, or application steps (English or Hindi)...",
    submit_mode="disable",
)

active_prompt: str | None = None
active_scheme_id: str | None = None if chosen_scheme_key == "__ALL__" else chosen_scheme_key

if typed_prompt:
    active_prompt = typed_prompt
elif pending_faq is not None:
    active_prompt = pending_faq["prompt"]
    # Respect user's manual scheme filter if set; otherwise use FAQ's focused scheme where helpful
    if active_scheme_id is None and pending_faq.get("scheme_id"):
        active_scheme_id = pending_faq["scheme_id"]

if active_prompt:
    st.session_state["chat_in_flight"] = True
    try:
        history_payload = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["chat_messages"][-6:]
        ]
        st.session_state["chat_messages"].append({"role": "user", "content": active_prompt})

        with st.chat_message("user"):
            st.markdown(active_prompt)

        with st.chat_message("assistant"):
            with st.status("Searching official scheme PDFs & generating cited answer...", type="compact") as status:
                try:
                    resp = client.ask_assistant(
                        question=active_prompt,
                        scheme_id=active_scheme_id,
                        government_level=None if gov_scope == "All" else gov_scope,
                        top_k=5,
                        history=history_payload,
                    )
                    if resp.get("llm_used"):
                        status.update(label="Grounded answer ready", state="complete")
                    else:
                        status.update(label="Retrieved official evidence", state="complete")
                except BackendAPIError as exc:
                    err_label = "Backend timed out" if exc.error_kind == "timeout" else "Backend connection error"
                    status.update(label=err_label, state="error")
                    st.error(str(exc), icon=":material/error:")
                    st.session_state["chat_messages"].append(
                        {"role": "assistant", "content": f"Error: {exc}", "citations": [], "notice": err_label}
                    )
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
    finally:
        st.session_state["chat_in_flight"] = False

    if pending_faq is not None:
        st.rerun()

render_footer()
