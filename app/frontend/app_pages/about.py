"""About / How It Works page explaining architecture, privacy, and official sources."""

from __future__ import annotations

import streamlit as st

from app.frontend.components.scheme_cards import render_disclaimer_banner

st.title("How SchemeSaathi works", icon=":material/info:")
render_disclaimer_banner()

c1, c2 = st.columns(2)

with c1:
    with st.container(border=True):
        st.markdown("### 1. Rule-based eligibility engine")
        st.write(
            "Eligibility decisions are never left to an LLM. Each scheme's verified criteria "
            "(income ceilings, category, education level, domicile, disability percentage, etc.) are "
            "stored as structured JSON rules in SQLite and evaluated deterministically using explicit "
            "operators (`equals`, `in`, `less_than_or_equal`, `between`, `ALL`, `ANY`)."
        )
        st.markdown(
            "- **PASS**: Profile field is provided and satisfies the rule.\n"
            "- **FAIL**: Profile field is provided and fails a mandatory rule.\n"
            "- **UNKNOWN**: Profile field was left blank / 'Prefer not to say', or the official rule is unverified."
        )

with c2:
    with st.container(border=True):
        st.markdown("### 2. Document-grounded RAG assistant")
        st.write(
            "Ask SchemeSaathi extracts text page-by-page from downloaded official government PDFs (PyMuPDF) "
            "and official portal pages (BeautifulSoup), splits them into overlapping chunks preserving page numbers "
            "and URLs, embeds them using `paraphrase-multilingual-MiniLM-L12-v2`, indexes them in FAISS, and passes "
            "only the top retrieved passages to Gemini with strict citation instructions."
        )

with st.container(border=True):
    st.markdown("### Privacy & safety design")
    st.markdown(
        "- **No PII collected**: Never asks for Aadhaar numbers, bank accounts, passwords, or certificate IDs.\n"
        "- **Session-only profile**: Profile inputs live only in `st.session_state` and are not persisted.\n"
        "- **Zero PII to Gemini**: Only the user's scheme question and official retrieved excerpts are sent to the LLM.\n"
        "- **Honest fallbacks**: When `GEMINI_API_KEY` is absent or rate-limited, SchemeSaathi still serves "
        "deterministic eligibility evaluation and raw retrieved official excerpts without fabricating answers."
    )

with st.container(border=True):
    st.markdown("### Official reference portals")
    st.markdown(
        "- Government of India myScheme: https://www.myscheme.gov.in/\n"
        "- National Scholarship Portal (NSP): https://scholarships.gov.in/\n"
        "- Rajasthan Social Justice & Empowerment Department (SJE): https://sje.rajasthan.gov.in/"
    )
