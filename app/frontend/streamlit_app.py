"""Main entry point for the SchemeSaathi Streamlit frontend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.frontend.components.layout import render_brand_and_theme_bar
from app.frontend.components.styles import inject_theme_css
from app.frontend.site_config import (
    APP_NAME,
    APP_SUBTITLE,
    APP_TITLE,
    FAVICON_PNG_PATH,
    LOGO_PNG_PATH,
    OFFICIAL_PORTALS,
)

page_icon = str(FAVICON_PNG_PATH) if FAVICON_PNG_PATH.exists() else ":material/account_balance:"

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=page_icon,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Session-only state (never persisted to disk)
st.session_state.setdefault("ui_theme", "light")
st.session_state.setdefault("selected_scheme_id", None)
st.session_state.setdefault("chat_scheme_filter", None)
st.session_state.setdefault("chat_messages", [])

inject_theme_css(st.session_state["ui_theme"])

pages = [
    st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("app_pages/find_schemes.py", title="Find Schemes", icon=":material/person_search:"),
    st.Page("app_pages/ask_assistant.py", title="Ask SchemeSaathi", icon=":material/forum:"),
    st.Page("app_pages/compare_schemes.py", title="Compare Schemes", icon=":material/compare_arrows:"),
]

current_page = st.navigation(pages, position="top")

with st.sidebar:
    if LOGO_PNG_PATH.exists():
        st.image(str(LOGO_PNG_PATH), width=48)
    st.markdown(f"### {APP_NAME}")
    st.caption(APP_SUBTITLE)
    st.markdown("**Official Government Portals**")
    for label, url in OFFICIAL_PORTALS:
        st.markdown(f"- [{label}]({url})")

render_brand_and_theme_bar()
current_page.run()
