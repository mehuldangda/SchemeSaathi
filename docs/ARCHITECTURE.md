# SchemeSaathi System Architecture

SchemeSaathi keeps rule-based eligibility evaluation separate from generative document Q&A and keeps the Streamlit UI decoupled from backend database queries and LLM calls.

## Architecture Flow

```text
User Browser (Light / Dark Mode)
        |
Streamlit Frontend (:8501 · app/frontend/)
        |  HTTP REST JSON via HTTPX (BACKEND_URL)
FastAPI Backend (:8000 · app/backend/)
   |                               |
   v                               v
Discovery & Eligibility Engine    RAG Pipeline
(Pure Python · Zero LLM)          (LangChain + ChatGroq)
   |                               |
   v                               v
SQLite Database                   Sentence Transformers (384-d)
(19 Schemes · 33 PDFs)            + FAISS IndexFlatIP (1,434 Chunks)
```

## Key Design Decisions

1. **Separated Rule Engine and RAG:** `eligibility_engine.py` and `discovery_service.py` have zero LLM imports. Groq (`rag_service.py`) explains retrieved official documents in English and never makes binding eligibility approvals.
2. **Discovery-First -> Follow-Up Eligibility:** Initial discovery asks only State of residence (plus 4 optional fields). Checking a specific scheme walks its rule tree and collects only unresolved fields from `FIELD_REGISTRY`.
3. **Decoupled Backend API:** Streamlit calls FastAPI over HTTP (`api_client.py`), keeping SQLite access, PyTorch embeddings, FAISS search, and `GROQ_API_KEY` on the backend.
4. **Separate Vector Store & Metadata:** `index.faiss` stores normalized `float32` 384-d vectors while `chunks_metadata.json` holds chunk text and PDF page provenance (`page_number`, `source_document`, `official_source_url`).
5. **Privacy-First Sessions:** User profiles contain no Aadhaar, bank, password, or certificate numbers, stay strictly in `st.session_state`, and are never stored in SQLite or sent unnecessarily to Groq.
