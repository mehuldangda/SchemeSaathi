# SchemeSaathi System Architecture

SchemeSaathi separates deterministic rule evaluation from generative document Q&A, and keeps presentation (Streamlit) decoupled from persistence, vector search, and LLM calls (FastAPI).

## Architecture Diagram

```mermaid
flowchart TB
    U["User Browser (Desktop / Mobile)"] --> FE["Streamlit Frontend (:8501)<br/>4 Tabs: Home · Find Schemes · Ask SchemeSaathi · Compare Schemes<br/>Session-only UserProfile (st.session_state)"]
    FE -->|"HTTP REST JSON (api_client.py · BACKEND_URL)"| API["FastAPI Backend (:8000)<br/>Pydantic v2 Validation + CORS"]
    API --> EE["Deterministic Eligibility Engine<br/>(eligibility_engine.py · Zero LLM)"]
    API --> RAG["RAG Pipeline Service<br/>(rag_service.py + LangChain Prompt)"]
    API --> SS["Scheme Service<br/>(scheme_service.py)"]
    EE --> DB[("SQLite Database<br/>data/processed/schemesaathi.db<br/>19 Active Schemes · 33 Source Docs")]
    SS --> DB
    RAG --> RET["Retrieval Service<br/>(retrieval_service.py)"]
    RET --> ST["Sentence Transformers<br/>paraphrase-multilingual-MiniLM-L12-v2 (384-d)"]
    RET --> FAISS[("FAISS IndexFlatIP + Metadata JSON<br/>1,434 Chunks · Page-Preserved")]
    RAG -->|"Only when GEMINI_API_KEY set & score >= 0.25"| GEM["Gemini API<br/>(GEMINI_MODEL env var)"]
```

## Core Design Principles

1. **Two Strictly Separate Decision Systems**
   - **Rule-Based Eligibility Engine** (`app/backend/services/eligibility_engine.py`) has zero imports from LangChain or Gemini. Every rule is evaluated via deterministic comparison operators over `LeafRule` and nested `RuleGroup` (`ALL` / `ANY`) nodes stored in SQLite (`eligibility_rules_json`).
   - **RAG Q&A Pipeline** (`app/backend/services/rag_service.py`) retrieves official PDF passages and uses Gemini strictly for plain-language explanation and citation synthesis.

2. **Frontend–Backend Separation**
   - `app/frontend/` never reads SQLite files, loads SentenceTransformers/FAISS, or touches `GEMINI_API_KEY`.
   - `SchemeSaathiClient` (`app/frontend/api_client.py`) communicates exclusively via JSON over HTTP (`BACKEND_URL`) with the 7 REST endpoints in `app/backend/api/routes.py`.

3. **Separated Vector Store & Provenance Metadata**
   - `data/vector_store/index.faiss` stores only L2-normalized `float32` 384-dimensional vectors (`faiss.IndexFlatIP`).
   - `data/vector_store/chunks_metadata.json` holds chunk text and verifiable provenance (`chunk_id`, `scheme_id`, `scheme_name`, `source_document`, `source_type`, `official_source_url`, `page_number`, `section`, `department`, `state`, `document_date`) aligned 1:1 by FAISS row index.

4. **Privacy-First Defaults**
   - `UserProfile` (`app/backend/schemas/profile.py`) uses progressive disclosure for student/category/conditional fields and excludes Aadhaar numbers, bank accounts, passwords, and certificate numbers.
   - Profiles stay in browser session state (`st.session_state`), are never written to SQLite, and are never forwarded to Gemini.

5. **Graceful Degradation**
   - If `GEMINI_API_KEY` is unset or rate-limited (`429`), scheme discovery, deterministic eligibility evaluation, scheme details, comparison, and semantic FAISS retrieval still operate normally while `Ask SchemeSaathi` returns a clear fallback notice alongside the genuine retrieved excerpts.
