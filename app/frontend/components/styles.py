"""Curated CSS styling for SchemeSaathi inspired by clean civic editorial typography."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --ss-bg: #FAF9F6;
  --ss-surface: #FFFFFF;
  --ss-surface-muted: #F3F5F8;
  --ss-ink: #0F172A;
  --ss-muted: #475569;
  --ss-border: rgba(15, 23, 42, 0.10);
  --ss-cobalt: #1D4ED8;
  --ss-cobalt-soft: rgba(29, 78, 216, 0.08);
  --ss-accent: #E05D38;
  --ss-shadow: 0 6px 24px rgba(15, 23, 42, 0.05);
}

/* Subtle architectural grid canvas */
[data-testid="stAppViewContainer"] {
  background-color: var(--ss-bg);
  background-image:
    radial-gradient(60% 45% at 50% 0%, rgba(29, 78, 216, 0.06) 0%, rgba(250, 249, 246, 0) 70%),
    linear-gradient(to right, rgba(15, 23, 42, 0.025) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(15, 23, 42, 0.025) 1px, transparent 1px);
  background-size: 100% 100%, 64px 64px, 64px 64px;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--ss-ink);
}

[data-testid="stHeader"] {
  background: rgba(250, 249, 246, 0.85);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--ss-border);
}

/* Centered editorial width — generous top padding keeps content clear of fixed Streamlit top nav */
[data-testid="stMainBlockContainer"] {
  max-width: 1080px;
  padding-top: 5.25rem !important;
  padding-bottom: 3rem;
}

/* Hide Streamlit Deploy toolbar button for cleaner presentation */
[data-testid="stAppDeployButton"] {
  display: none;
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

/* Allow long status badges to wrap gracefully on narrow viewports */
[data-testid="stMarkdownContainer"] span,
[data-testid="stBadge"] {
  max-width: 100%;
}

/* Clean semantic HTML tables (Condition Breakdown & Scheme Comparison) */
.ss-table-wrap {
  width: 100%;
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
  vertical-align: top;
  overflow-wrap: anywhere;
  white-space: normal;
}

.ss-table tr:last-child td {
  border-bottom: none;
}

.ss-table td.ss-field-col {
  font-weight: 600;
  background: #F8FAFC;
  color: var(--ss-ink);
  width: 18%;
  min-width: 135px;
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
  background: #DCFCE7;
  color: #166534;
}

.ss-status-fail {
  background: #FEE2E2;
  color: #991B1B;
}

.ss-status-unknown {
  background: #FEF3C7;
  color: #92400E;
}

/* Hero Banner */
.ss-hero {
  background: linear-gradient(135deg, #FFFFFF 0%, #F2F6FF 65%, #FFF8F5 100%);
  border: 1px solid rgba(29, 78, 216, 0.14);
  border-radius: 22px;
  padding: 2.4rem 2.4rem 2.1rem 2.4rem;
  box-shadow: 0 12px 36px rgba(15, 23, 42, 0.06);
  margin-bottom: 1.25rem;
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
  border: 1px solid rgba(29, 78, 216, 0.18);
  padding: 0.30rem 0.78rem;
  border-radius: 999px;
  margin-bottom: 1rem;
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
  font-size: clamp(2.0rem, 4.1vw, 3.05rem);
  font-weight: 800;
  line-height: 1.08;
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
  font-size: 1.04rem;
  line-height: 1.62;
  color: var(--ss-muted);
  max-width: 700px;
  margin: 0;
}

/* Unified Page Header */
.ss-page-header {
  border-bottom: 1px solid var(--ss-border);
  padding-bottom: 1rem;
  margin-bottom: 1.4rem;
}

.ss-kicker {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.74rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ss-cobalt);
  margin-bottom: 0.35rem;
}

.ss-page-title {
  font-family: 'Bricolage Grotesque', 'Inter', sans-serif;
  font-size: clamp(1.65rem, 3vw, 2.2rem);
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--ss-ink);
  margin: 0 0 0.3rem 0;
}

.ss-page-sub {
  font-size: 0.96rem;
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
  border: 1px solid rgba(29, 78, 216, 0.20);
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

/* Disclaimer Box */
.ss-disclaimer {
  margin-top: 1.5rem;
  padding: 0.85rem 1.05rem;
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.03);
  border: 1px solid var(--ss-border);
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--ss-muted);
}

/* Personal Footer */
.ss-footer {
  margin-top: 1.75rem;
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
  gap: 1rem;
  align-items: center;
}

.ss-footer-links a {
  color: var(--ss-ink);
  text-decoration: none;
  font-weight: 500;
  border-bottom: 1px solid rgba(15, 23, 42, 0.18);
  padding-bottom: 1px;
  transition: color 0.15s ease, border-color 0.15s ease;
}

.ss-footer-links a:hover {
  color: var(--ss-cobalt);
  border-color: var(--ss-cobalt);
}

@media (max-width: 768px) {
  [data-testid="stMainBlockContainer"] {
    padding-top: 4.5rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
  }
  .ss-hero {
    padding: 1.35rem 1.15rem;
    border-radius: 16px;
  }
  .ss-footer {
    flex-direction: column;
    align-items: flex-start;
  }
  [data-testid="stBadge"],
  [data-testid="stBadge"] * {
    white-space: normal !important;
    word-break: break-word !important;
    height: auto !important;
    line-height: 1.3 !important;
  }
}
</style>
"""


def inject_theme_css() -> None:
    """Inject SchemeSaathi editorial typography and layout styles."""
    st.html(CUSTOM_CSS)
