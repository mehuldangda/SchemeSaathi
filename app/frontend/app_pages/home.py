"""Landing page for SchemeSaathi."""

from __future__ import annotations

import streamlit as st

from app.frontend.api_client import BackendAPIError, get_api_client
from app.frontend.components.layout import render_footer

# Hero Section
st.html(
    """
    <section class="ss-hero">
      <div class="ss-eyebrow">
        <span class="ss-eyebrow-dot"></span>
        <span>SCHEMESAATHI · CENTRAL &amp; RAJASTHAN SCHEMES</span>
      </div>
      <h1 class="ss-hero-title">
        Discover the right government schemes,
        <span class="ss-hero-serif">before you apply</span><span class="ss-accent-dot">.</span>
      </h1>
      <p class="ss-hero-lead">
        Enter a few basic profile details to check eligibility against verified official rules—never LLM
        guesses—and ask questions grounded in official Central &amp; Rajasthan PDF guidelines with exact page citations.
      </p>
    </section>
    """
)

with st.container(horizontal=True):
    if st.button("Find Relevant Schemes", type="primary", icon=":material/person_search:"):
        st.session_state["selected_scheme_id"] = None
        st.switch_page("app_pages/find_schemes.py")
    if st.button("Ask SchemeSaathi", icon=":material/forum:"):
        st.switch_page("app_pages/ask_assistant.py")

st.space("small")

# How It Works — 3 Simple Steps
st.markdown("#### How it works")
s1, s2, s3 = st.columns(3)

with s1:
    with st.container(border=True, height="stretch"):
        st.html(
            """
            <div class="ss-step-badge">01</div>
            <div class="ss-card-title">Enter basic profile details</div>
            <p class="ss-card-copy">
              Share core information like age, state, annual family income, social category, and student status.
              Optional fields stay tucked away, and no Aadhaar or bank details are ever requested.
            </p>
            """
        )

with s2:
    with st.container(border=True, height="stretch"):
        st.html(
            """
            <div class="ss-step-badge">02</div>
            <div class="ss-card-title">Discover matching schemes</div>
            <p class="ss-card-copy">
              A deterministic rule engine evaluates your profile with explicit PASS, FAIL, or UNKNOWN status per
              criterion. Missing details are never treated as passing.
            </p>
            """
        )

with s3:
    with st.container(border=True, height="stretch"):
        st.html(
            """
            <div class="ss-step-badge">03</div>
            <div class="ss-card-title">Understand rules &amp; ask sources</div>
            <p class="ss-card-copy">
              Inspect document checklists, compare schemes side by side, or ask SchemeSaathi in English or Hindi
              with verifiable PDF and page-number citations.
            </p>
            """
        )

st.space("small")

# Trust, Transparency & Verified Coverage
client = get_api_client()
schemes_count = 19
try:
    health_data = client.health()
    schemes_count = int(health_data.get("schemes_loaded", 19))
except BackendAPIError:
    health_data = None

left, right = st.columns([3, 2])

with left:
    with st.container(border=True, height="stretch"):
        st.markdown("#### :material/verified_user: Trust & transparency")
        st.markdown(
            "- **Official PDFs as primary sources:** Built exclusively from text-extractable circulars and FAQs "
            "published on the National Scholarship Portal (`scholarships.gov.in`), Rajasthan HTE (`hte.rajasthan.gov.in`), "
            "and Rajasthan SJE (`sje.rajasthan.gov.in`).\n"
            "- **Deterministic eligibility, never LLM guessing:** The LLM never approves or rejects applicants; every "
            "condition is evaluated by structured Python rules.\n"
            "- **Grounded citations & honest exclusions:** Responses cite exact PDF names and page numbers. Schemes "
            "whose official PDFs are un-OCRed image scans are excluded rather than guessed from unofficial blogs."
        )

with right:
    with st.container(border=True, height="stretch"):
        st.markdown("#### :material/inventory_2: Verified active coverage")
        st.markdown(
            f"- **{schemes_count} verified active schemes** (16 Central · 3 Rajasthan)\n"
            "- **33 official guideline & FAQ PDFs** indexed by page\n"
            "- **Covers:** Higher education, technical degree/diploma (AICTE), merit (CSSS/NMMSS/SVS), "
            "SC/ST/OBC/EBC/DNT, disability (DEPwD/Saksham), coaching, and worker welfare\n"
            "- **Excluded & archived:** 3 scanned/incomplete state entries logged transparently in our audit manifest"
        )

render_footer()
