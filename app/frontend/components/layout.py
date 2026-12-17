"""Shared page header, disclaimer, and personal branding footer components."""

from __future__ import annotations

import html

import streamlit as st

from app.frontend.site_config import (
    AUTHOR_NAME,
    AUTHOR_ROLE,
    CONTACT_EMAIL,
    DISCLAIMER_TEXT,
    GITHUB_URL,
    LINKEDIN_URL,
    PORTFOLIO_URL,
    PROJECT_REPO_URL,
)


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
