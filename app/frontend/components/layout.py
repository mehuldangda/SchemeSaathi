"""Shared top brand/theme bar, editorial page headers, disclaimer, and author footer."""

from __future__ import annotations

import base64
import html
from functools import lru_cache

import streamlit as st

from app.frontend.site_config import (
    APP_NAME,
    AUTHOR_NAME,
    AUTHOR_ROLE,
    CONTACT_EMAIL,
    DISCLAIMER_TEXT,
    GITHUB_URL,
    LINKEDIN_URL,
    LOGO_PNG_PATH,
    LOGO_SVG_PATH,
    PORTFOLIO_URL,
    PROJECT_REPO_URL,
)


@lru_cache(maxsize=1)
def get_logo_data_uri() -> str:
    """Load the local SchemeSaathi SVG/PNG logo as a safe inline data URI."""
    if LOGO_PNG_PATH.exists():
        b64 = base64.b64encode(LOGO_PNG_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    if LOGO_SVG_PATH.exists():
        b64 = base64.b64encode(LOGO_SVG_PATH.read_bytes()).decode("ascii")
        return f"data:image/svg+xml;base64,{b64}"
    return ""


def render_brand_and_theme_bar() -> None:
    """Render top brand logo on the left and persistent Light/Dark theme switch on top right."""
    current_theme = st.session_state.get("ui_theme", "light")
    left, right = st.columns([5, 2], vertical_alignment="center")

    with left:
        uri = get_logo_data_uri()
        img_tag = (
            f'<img src="{uri}" alt="SchemeSaathi Logo" width="32" height="32" style="border-radius:8px;flex-shrink:0;" />'
            if uri
            else ""
        )
        st.html(
            f"""
            <div class="ss-brand-strip">
              {img_tag}
              <div>
                <div class="ss-brand-name">{html.escape(APP_NAME)}</div>
                <div class="ss-brand-sub">Central &amp; Rajasthan Schemes</div>
              </div>
            </div>
            """
        )

    with right:
        c_align = st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center")
        with c_align:
            is_dark = current_theme == "dark"
            btn_label = "Light mode" if is_dark else "Dark mode"
            btn_icon = ":material/light_mode:" if is_dark else ":material/dark_mode:"
            if st.button(btn_label, key="ss_theme_toggle_btn", icon=btn_icon, type="secondary"):
                st.session_state["ui_theme"] = "light" if is_dark else "dark"
                st.rerun()


def render_page_header(kicker: str, title: str, subtitle: str) -> None:
    """Render a consistent editorial page header matching SchemeSaathi typography."""
    st.html(
        f"""
        <div class="ss-page-header">
          <div class="ss-kicker">{html.escape(kicker)}</div>
          <h1 class="ss-page-title">{html.escape(title)}</h1>
          <p class="ss-page-sub">{html.escape(subtitle)}</p>
        </div>
        """
    )


def render_disclaimer() -> None:
    """Render the mandatory independent educational disclaimer cleanly."""
    st.html(
        f"""
        <div class="ss-disclaimer">
          <strong>Disclaimer:</strong> {html.escape(DISCLAIMER_TEXT)}
        </div>
        """
    )


def render_footer() -> None:
    """Render disclaimer and subtle personal branding footer across all pages."""
    render_disclaimer()
    st.html(
        f"""
        <footer class="ss-footer">
          <div>
            <span class="ss-footer-brand">Made by {html.escape(AUTHOR_NAME)}</span>
            <span> · {html.escape(AUTHOR_ROLE)}</span>
          </div>
          <div class="ss-footer-links">
            <a href="{html.escape(PROJECT_REPO_URL)}" target="_blank" rel="noopener noreferrer">Repo</a>
            <a href="{html.escape(GITHUB_URL)}" target="_blank" rel="noopener noreferrer">GitHub</a>
            <a href="{html.escape(PORTFOLIO_URL)}" target="_blank" rel="noopener noreferrer">Portfolio</a>
            <a href="{html.escape(LINKEDIN_URL)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>
            <a href="mailto:{html.escape(CONTACT_EMAIL)}">{html.escape(CONTACT_EMAIL)}</a>
          </div>
        </footer>
        """
    )
