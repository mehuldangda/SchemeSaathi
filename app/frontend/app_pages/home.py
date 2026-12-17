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
        Discover relevant Central &amp; Rajasthan schemes with just your state, verify scheme-specific eligibility
        deterministically—never LLM guesses—and ask English or Hindi questions grounded in official PDF citations.
      </p>
    </section>
    """
)

with st.container(horizontal=True, wrap=True):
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
            <div class="ss-card-title">Discover with minimal info</div>
            <p class="ss-card-copy">
              Start with only your state of residence (and optional age, category, student status, or income).
              Missing fields never penalize your results, and Aadhaar or bank details are never asked.
            </p>
            """
        )

with s2:
    with st.container(border=True, height="stretch"):
        st.html(
            """
            <div class="ss-step-badge">02</div>
            <div class="ss-card-title">Verify scheme-specific rules</div>
            <p class="ss-card-copy">
              Select any scheme and click Check Eligibility to answer only its unresolved criteria.
              Our pure-Python rule engine outputs transparent PASS, FAIL, or UNKNOWN verdicts.
            </p>
            """
        )

with s3:
    with st.container(border=True, height="stretch"):
        st.html(
            """
            <div class="ss-step-badge">03</div>
            <div class="ss-card-title">Review checklists &amp; ask PDFs</div>
            <p class="ss-card-copy">
              Inspect required document checklists, compare schemes side by side, or ask SchemeSaathi via Groq + FAISS
              in English or Hindi with exact PDF and page-number citations.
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
            "- **Deterministic eligibility, never LLM guessing:** Groq never approves or rejects applicants; every "
            "condition is evaluated by structured Python rules with three-valued (`PASS`/`FAIL`/`UNKNOWN`) logic.\n"
            "- **Grounded citations & honest exclusions:** Responses cite exact PDF names and page numbers. Schemes "
            "whose official PDFs are un-OCRed image scans are excluded rather than guessed from unofficial blogs."
        )

with right:
    with st.container(border=True, height="stretch"):
        st.markdown("#### :material/inventory_2: Verified active coverage")
        st.markdown(
            f"- **{schemes_count} verified active schemes** (16 Central · 3 Rajasthan)\n"
            "- **33 official guideline & FAQ PDFs** (**1,434 indexed chunks**)\n"
            "- **Covers:** Higher education, technical degree/diploma (AICTE), merit (CSSS/NMMSS/SVS), "
            "SC/ST/OBC/EBC/DNT, disability (DEPwD/Saksham), coaching, and worker welfare\n"
            "- **Excluded & archived:** 3 scanned/incomplete state entries logged transparently in our audit manifest"
        )

render_footer()
