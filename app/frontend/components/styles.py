"""Design-token CSS for Light & Dark modes and multi-viewport responsiveness."""

from __future__ import annotations

import streamlit as st

LIGHT_TOKENS = """
  --ss-bg: #FAF9F6;
  --ss-header-bg: rgba(250, 249, 246, 0.90);
  --ss-grid-line: rgba(15, 23, 42, 0.025);
  --ss-glow: rgba(29, 78, 216, 0.06);
  --ss-surface: #FFFFFF;
  --ss-surface-muted: #F3F5F8;
  --ss-input-bg: #FFFFFF;
  --ss-ink: #0F172A;
  --ss-muted: #475569;
  --ss-border: rgba(15, 23, 42, 0.11);
  --ss-cobalt: #1D4ED8;
  --ss-cobalt-soft: rgba(29, 78, 216, 0.09);
  --ss-accent: #E05D38;
  --ss-shadow: 0 6px 24px rgba(15, 23, 42, 0.05);
  --ss-hero-grad: linear-gradient(135deg, #FFFFFF 0%, #F2F6FF 65%, #FFF8F5 100%);
  --ss-hero-border: rgba(29, 78, 216, 0.15);
  --ss-table-field-bg: #F8FAFC;
  --ss-code-bg: #F1F5F9;
  --ss-disclaimer-bg: rgba(15, 23, 42, 0.03);
  --ss-pass-bg: #DCFCE7;
  --ss-pass-ink: #166534;
  --ss-fail-bg: #FEE2E2;
  --ss-fail-ink: #991B1B;
  --ss-unknown-bg: #FEF3C7;
  --ss-unknown-ink: #92400E;
"""

DARK_TOKENS = """
  --ss-bg: #0B1220;
  --ss-header-bg: rgba(11, 18, 32, 0.92);
  --ss-grid-line: rgba(148, 163, 184, 0.045);
  --ss-glow: rgba(56, 189, 248, 0.09);
  --ss-surface: #111A2E;
  --ss-surface-muted: #17223B;
  --ss-input-bg: #0F172A;
  --ss-ink: #F1F5F9;
  --ss-muted: #94A3B8;
  --ss-border: rgba(148, 163, 184, 0.22);
  --ss-cobalt: #60A5FA;
  --ss-cobalt-soft: rgba(96, 165, 250, 0.14);
  --ss-accent: #FB923C;
  --ss-shadow: 0 8px 28px rgba(0, 0, 0, 0.35);
  --ss-hero-grad: linear-gradient(135deg, #111A2E 0%, #152340 62%, #1D2136 100%);
  --ss-hero-border: rgba(96, 165, 250, 0.26);
  --ss-table-field-bg: #152038;
  --ss-code-bg: #1E293B;
  --ss-disclaimer-bg: rgba(148, 163, 184, 0.08);
  --ss-pass-bg: rgba(34, 197, 94, 0.18);
  --ss-pass-ink: #86EFAC;
  --ss-fail-bg: rgba(239, 68, 68, 0.20);
  --ss-fail-ink: #FCA5A5;
  --ss-unknown-bg: rgba(245, 158, 11, 0.20);
  --ss-unknown-ink: #FDE68A;
"""

BASE_STYLES = """
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  __THEME_TOKENS__
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  background-color: var(--ss-bg) !important;
  color: var(--ss-ink) !important;
  overflow-x: clip;
}

[data-testid="stAppViewContainer"] {
  background-image:
    radial-gradient(60% 45% at 50% 0%, var(--ss-glow) 0%, transparent 70%),
    linear-gradient(to right, var(--ss-grid-line) 1px, transparent 1px),
    linear-gradient(to bottom, var(--ss-grid-line) 1px, transparent 1px);
  background-size: 100% 100%, 64px 64px, 64px 64px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

[data-testid="stHeader"] {
  background: var(--ss-header-bg) !important;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--ss-border) !important;
}

[data-testid="stHeader"] * {
  color: var(--ss-ink) !important;
}

[data-testid="stSidebar"] {
  background-color: var(--ss-surface) !important;
  border-right: 1px solid var(--ss-border) !important;
}

[data-testid="stSidebar"] * {
  color: var(--ss-ink) !important;
}

/* Keep bottom chat input dock synchronized with active theme */
[data-testid="stBottom"],
[data-testid="stBottom"] > div {
  background-color: var(--ss-bg) !important;
  border-top: 1px solid var(--ss-border);
}

[data-testid="stChatInput"] textarea {
  background-color: var(--ss-input-bg) !important;
  color: var(--ss-ink) !important;
}

/* Main centered editorial width with clearance under fixed top nav */
[data-testid="stMainBlockContainer"] {
  max-width: 1120px;
  padding-top: 4.5rem !important;
  padding-bottom: 3rem;
}

[data-testid="stAppDeployButton"] {
  display: none;
}

/* Typography & Markdown colors across themes */
[data-testid="stMainBlockContainer"] h1,
[data-testid="stMainBlockContainer"] h2,
[data-testid="stMainBlockContainer"] h3,
[data-testid="stMainBlockContainer"] h4,
[data-testid="stMainBlockContainer"] p,
[data-testid="stMainBlockContainer"] li,
[data-testid="stMainBlockContainer"] label,
[data-testid="stMetricValue"] {
  color: var(--ss-ink) !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stMetricLabel"] {
  color: var(--ss-muted) !important;
}

[data-testid="stMainBlockContainer"] code {
  background-color: var(--ss-code-bg) !important;
  color: var(--ss-cobalt) !important;
  padding: 0.1rem 0.35rem;
  border-radius: 5px;
}

/* Inputs, selectboxes, expanders, and buttons */
.stTextInput input,
.stNumberInput input,
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
  background-color: var(--ss-input-bg) !important;
  color: var(--ss-ink) !important;
  border-color: var(--ss-border) !important;
}

.stApp [data-testid="stBaseButton-primary"] {
  background-color: #1D4ED8 !important;
  color: #FFFFFF !important;
  border-color: #1D4ED8 !important;
}

.stApp [data-testid="stBaseButton-primary"] *,
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-primary"] p,
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-primary"] span {
  color: #FFFFFF !important;
}

.stApp [data-testid="stBaseButton-primary"]:hover {
  background-color: #1E40AF !important;
  border-color: #1E40AF !important;
}

[data-testid="stExpander"] {
  background-color: var(--ss-surface) !important;
  border: 1px solid var(--ss-border) !important;
  border-radius: 14px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * {
  color: var(--ss-ink) !important;
}

[data-testid="stChatMessage"] {
  background-color: var(--ss-surface) !important;
  border: 1px solid var(--ss-border) !important;
  border-radius: 14px !important;
  padding: 0.75rem 1rem !important;
}

/* Bordered containers as crisp cards */
[data-testid="stVerticalBlockBorderWrapper"] > div {
  border-radius: 16px !important;
  border: 1px solid var(--ss-border) !important;
  background-color: var(--ss-surface) !important;
  box-shadow: var(--ss-shadow);
  max-width: 100%;
  overflow-wrap: anywhere;
}

[data-testid="stMarkdownContainer"] span,
[data-testid="stBadge"] {
  max-width: 100%;
}

/* Dark mode secondary buttons & segmented controls readability */
__DARK_EXTRA_CSS__

/* Brand + Theme top bar */
.ss-brand-strip {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  padding: 0.15rem 0;
}

.ss-brand-name {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-size: 1.05rem;
  font-weight: 800;
  color: var(--ss-ink);
  letter-spacing: -0.02em;
  line-height: 1.1;
}

.ss-brand-sub {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.68rem;
  color: var(--ss-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

/* Hero Banner */
.ss-hero {
  background: var(--ss-hero-grad);
  border: 1px solid var(--ss-hero-border);
  border-radius: 22px;
  padding: 2.2rem 2.2rem 2.0rem 2.2rem;
  box-shadow: var(--ss-shadow);
  margin-bottom: 1.15rem;
}

.ss-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ss-cobalt);
  background: var(--ss-cobalt-soft);
  border: 1px solid var(--ss-hero-border);
  padding: 0.30rem 0.78rem;
  border-radius: 999px;
  margin-bottom: 0.95rem;
}

.ss-eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: var(--ss-accent);
  display: inline-block;
}

.ss-hero-title {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-size: clamp(1.85rem, 4.0vw, 2.95rem);
  font-weight: 800;
  line-height: 1.09;
  letter-spacing: -0.03em;
  color: var(--ss-ink);
  margin: 0 0 0.85rem 0;
}

.ss-hero-serif {
  font-family: 'Instrument Serif', Georgia, serif;
  font-style: italic;
  font-weight: 400;
  color: var(--ss-cobalt);
  font-size: 1.08em;
}

.ss-accent-dot {
  color: var(--ss-accent);
}

.ss-hero-lead {
  font-size: 1.02rem;
  line-height: 1.62;
  color: var(--ss-muted);
  max-width: 720px;
  margin: 0;
}

/* Unified Page Header */
.ss-page-header {
  border-bottom: 1px solid var(--ss-border);
  padding-bottom: 0.95rem;
  margin-bottom: 1.25rem;
}

.ss-kicker {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.74rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ss-cobalt);
  margin-bottom: 0.3rem;
}

.ss-page-title {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-size: clamp(1.55rem, 3vw, 2.15rem);
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--ss-ink);
  margin: 0 0 0.25rem 0;
}

.ss-page-sub {
  font-size: 0.95rem;
  color: var(--ss-muted);
  margin: 0;
}

/* Step Cards */
.ss-step-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 999px;
  background: var(--ss-cobalt-soft);
  border: 1px solid var(--ss-hero-border);
  color: var(--ss-cobalt);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.76rem;
  font-weight: 600;
  margin-bottom: 0.65rem;
}

.ss-card-title {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-size: 1.08rem;
  font-weight: 700;
  color: var(--ss-ink);
  margin: 0 0 0.35rem 0;
}

.ss-card-copy {
  font-size: 0.92rem;
  line-height: 1.55;
  color: var(--ss-muted);
  margin: 0;
}

/* Clean Semantic HTML Tables */
.ss-table-wrap {
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  border: 1px solid var(--ss-border);
  border-radius: 12px;
  background: var(--ss-surface);
  margin: 0.35rem 0 0.75rem 0;
}

.ss-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.86rem;
  line-height: 1.5;
  text-align: left;
  color: var(--ss-ink);
}

.ss-table th {
  background: var(--ss-surface-muted);
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-weight: 700;
  font-size: 0.82rem;
  color: var(--ss-ink);
  padding: 0.65rem 0.8rem;
  border-bottom: 1px solid var(--ss-border);
  vertical-align: top;
}

.ss-table td {
  padding: 0.6rem 0.8rem;
  border-bottom: 1px solid var(--ss-border);
  color: var(--ss-ink);
  vertical-align: top;
  overflow-wrap: anywhere;
  white-space: normal;
}

.ss-table td a {
  color: var(--ss-cobalt);
}

.ss-table tr:last-child td {
  border-bottom: none;
}

.ss-table td.ss-field-col {
  font-weight: 600;
  background: var(--ss-table-field-bg);
  color: var(--ss-ink);
  width: 18%;
  min-width: 125px;
}

.ss-status-pill {
  display: inline-block;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.16rem 0.5rem;
  border-radius: 999px;
  white-space: nowrap;
}

.ss-status-pass {
  background: var(--ss-pass-bg);
  color: var(--ss-pass-ink);
}

.ss-status-fail {
  background: var(--ss-fail-bg);
  color: var(--ss-fail-ink);
}

.ss-status-unknown {
  background: var(--ss-unknown-bg);
  color: var(--ss-unknown-ink);
}

/* Disclaimer & Footer */
.ss-disclaimer {
  margin-top: 1.5rem;
  padding: 0.85rem 1.05rem;
  border-radius: 12px;
  background: var(--ss-disclaimer-bg);
  border: 1px solid var(--ss-border);
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--ss-muted);
}

.ss-footer {
  margin-top: 1.5rem;
  padding-top: 1.15rem;
  border-top: 1px solid var(--ss-border);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  font-size: 0.85rem;
  color: var(--ss-muted);
}

.ss-footer-brand {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-weight: 700;
  color: var(--ss-ink);
}

.ss-footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.9rem;
  align-items: center;
}

.ss-footer-links a {
  color: var(--ss-ink);
  text-decoration: none;
  font-weight: 500;
  border-bottom: 1px solid var(--ss-border);
  padding-bottom: 1px;
  transition: color 0.15s ease, border-color 0.15s ease;
}

.ss-footer-links a:hover {
  color: var(--ss-cobalt);
  border-color: var(--ss-cobalt);
}

/* Tablet breakpoint (768px - 1024px) */
@media (max-width: 1024px) {
  [data-testid="stMainBlockContainer"] {
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
  }
}

/* Mobile breakpoints (360px - 768px) */
@media (max-width: 768px) {
  [data-testid="stMainBlockContainer"] {
    padding-top: 4.15rem !important;
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
  }
  .ss-hero {
    padding: 1.25rem 1.05rem;
    border-radius: 16px;
  }
  .ss-hero-title {
    font-size: 1.65rem;
  }
  .ss-footer {
    flex-direction: column;
    align-items: flex-start;
  }
  .ss-table th, .ss-table td {
    padding: 0.45rem 0.55rem;
    font-size: 0.80rem;
  }
  [data-testid="stBadge"],
  [data-testid="stBadge"] * {
    white-space: normal !important;
    word-break: break-word !important;
    height: auto !important;
    line-height: 1.3 !important;
  }
}
"""

DARK_EXTRA_CSS = """
.stApp [data-testid="stBaseButton-secondary"],
.stApp [data-testid="stBaseButton-secondary"] *,
.stApp [data-testid="stLinkButton"] a,
.stApp [data-testid="stLinkButton"] a *,
.stApp [data-testid="stBaseButton-tertiary"],
.stApp [data-testid="stBaseButton-tertiary"] * {
  background-color: var(--ss-surface-muted) !important;
  color: var(--ss-ink) !important;
  border-color: var(--ss-border) !important;
}

.stApp [data-testid="stBaseButton-primary"] {
  background-color: #2563EB !important;
  color: #FFFFFF !important;
  border-color: #2563EB !important;
}

.stApp [data-testid="stBaseButton-primary"] *,
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-primary"] p {
  color: #FFFFFF !important;
}

/* Segmented control pills (Student status Yes / No / Prefer not to say) */
[data-testid="stButtonGroup"] button,
[data-baseweb="button-group"] button,
[data-testid="stBaseButton-segmented_control"],
[data-testid="stBaseButton-segmented_control"] * {
  background-color: #17223B !important;
  color: #E2E8F0 !important;
  border-color: rgba(148, 163, 184, 0.25) !important;
}

[data-testid="stBaseButton-segmented_controlActive"],
[data-testid="stBaseButton-segmented_controlActive"] *,
[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-pressed="true"] *,
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"] * {
  background-color: #2563EB !important;
  color: #FFFFFF !important;
  border-color: #2563EB !important;
}

/* Text inputs, selectboxes & placeholders in dark mode */
.stApp [data-baseweb="input"],
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="base-input"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"],
.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="select"] > div > div {
  background-color: #0F172A !important;
  color: #F1F5F9 !important;
  border-color: rgba(148, 163, 184, 0.26) !important;
}

.stApp [data-baseweb="select"] span,
.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] svg {
  color: #F1F5F9 !important;
  fill: #F1F5F9 !important;
}

.stApp input::placeholder,
.stApp textarea::placeholder {
  color: #94A3B8 !important;
  opacity: 1 !important;
}

/* Chat input container & expanders in dark mode */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] textarea {
  background-color: #111A2E !important;
  color: #F1F5F9 !important;
  border-color: rgba(148, 163, 184, 0.28) !important;
}

[data-testid="stExpander"] details,
[data-testid="stExpander"] summary {
  background-color: #17223B !important;
  color: #F1F5F9 !important;
}

[data-baseweb="popover"],
ul[role="listbox"],
ul[role="listbox"] li {
  background-color: #111A2E !important;
  color: #F1F5F9 !important;
}

ul[role="listbox"] li:hover {
  background-color: #1E293B !important;
}

[data-baseweb="tag"] {
  background-color: rgba(96, 165, 250, 0.22) !important;
  color: #F1F5F9 !important;
}
"""


def inject_theme_css(theme: str = "light") -> None:
    """Inject SchemeSaathi editorial typography, Light/Dark design tokens, and responsive CSS."""
    is_dark = str(theme).lower() == "dark"
    tokens = DARK_TOKENS if is_dark else LIGHT_TOKENS
    extra = DARK_EXTRA_CSS if is_dark else ""
    css = BASE_STYLES.replace("__THEME_TOKENS__", tokens).replace("__DARK_EXTRA_CSS__", extra)
    st.html(f"<style>{css}</style>")
