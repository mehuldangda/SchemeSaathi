"""Main entry point for the SchemeSaathi Streamlit frontend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.frontend.components.styles import inject_theme_css
from app.frontend.site_config import APP_NAME, APP_SUBTITLE, OFFICIAL_PORTALS

st.set_page_config(
    page_title=f"{APP_NAME} — {APP_SUBTITLE}",
    page_icon=":material/account_balance:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme_css()

# Session-only state (never persisted to disk)
st.session_state.setdefault("selected_scheme_id", None)
st.session_state.setdefault("chat_scheme_filter", None)
st.session_state.setdefault("chat_messages", [])

pages = [
    st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("app_pages/find_schemes.py", title="Find Schemes", icon=":material/person_search:"),
    st.Page("app_pages/ask_assistant.py", title="Ask SchemeSaathi", icon=":material/forum:"),
    st.Page("app_pages/compare_schemes.py", title="Compare Schemes", icon=":material/compare_arrows:"),
]

current_page = st.navigation(pages, position="top")

with st.sidebar:
    st.markdown(f"### :material/account_balance: {APP_NAME}")
    st.caption(APP_SUBTITLE)
    st.markdown("**Official Government Portals**")
    for label, url in OFFICIAL_PORTALS:
        st.markdown(f"- [{label}]({url})")

current_page.run()
