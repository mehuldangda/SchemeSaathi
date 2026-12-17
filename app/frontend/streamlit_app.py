"""Main entry point for the SchemeSaathi Streamlit frontend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure project root is on sys.path so `app.*` imports resolve cleanly under `streamlit run`
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.frontend.components.scheme_cards import render_disclaimer_banner

st.set_page_config(
    page_title="SchemeSaathi — Government Scheme Discovery & Eligibility Assistant",
    page_icon=":material/account_balance:",
    layout="wide",
)

# Initialize session-only state (never persisted to disk)
st.session_state.setdefault("selected_scheme_id", None)
st.session_state.setdefault("chat_scheme_filter", None)
st.session_state.setdefault("chat_messages", [])

pages = [
    st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("app_pages/find_schemes.py", title="Find schemes", icon=":material/person_search:"),
    st.Page("app_pages/scheme_details.py", title="Scheme details", icon=":material/description:"),
    st.Page("app_pages/ask_assistant.py", title="Ask SchemeSaathi", icon=":material/forum:"),
    st.Page("app_pages/compare_schemes.py", title="Compare schemes", icon=":material/compare_arrows:"),
    st.Page("app_pages/about.py", title="How it works", icon=":material/info:"),
]

current_page = st.navigation(pages, position="top")

with st.sidebar:
    st.markdown("### :material/account_balance: SchemeSaathi")
    st.caption("AI-Powered Government Scheme Discovery & Eligibility Assistant")
    render_disclaimer_banner()
    st.caption(
        "Official portals: [myScheme](https://www.myscheme.gov.in/) · "
        "[NSP](https://scholarships.gov.in/) · "
        "[Rajasthan SJE](https://sje.rajasthan.gov.in/)"
    )

current_page.run()
