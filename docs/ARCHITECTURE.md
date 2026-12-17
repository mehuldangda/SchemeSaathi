# SchemeSaathi System Architecture

SchemeSaathi separates deterministic rule-based eligibility from generative document Q&A, keeps the Streamlit UI strictly decoupled from backend storage and AI inference, and adopts a Discovery-First workflow backed by SQLite, FAISS, Sentence Transformers, and Groq.

## Architecture Diagram

```mermaid
flowchart TB
    U["User Browser (360px - 1440px · Light / Dark Mode)"] --> FE["Streamlit Frontend (:8501)<br/>4 Tabs: Home · Find Schemes · Ask SchemeSaathi · Compare Schemes<br/>Brand Logo + Top-Right Theme Toggle + Session-Only Profile"]
    FE -->|"HTTP REST JSON (api_client.py · BACKEND_URL · Connect/Timeout/HTTP Errors)"| API["FastAPI Backend (:8000)<br/>9 REST Endpoints · Pydantic v2 + CORS"]
    API --> DISC["Discovery & Follow-Up Service<br/>(discovery_service.py + field_registry.py)"]
    DISC --> EE["Deterministic Eligibility Engine<br/>(eligibility_engine.py · Zero LLM · PASS/FAIL/UNKNOWN)"]
    API --> SS["Scheme Service<br/>(scheme_service.py)"]
    API --> RAG["RAG Pipeline Service<br/>(rag_service.py · Bounded Retry · Typed Error Mapping)"]
    EE --> DB[("SQLite Database<br/>data/processed/schemesaathi.db<br/>19 Active Schemes · 33 PDFs")]
    SS --> DB
    RAG --> RET["Retrieval Service<br/>(retrieval_service.py)"]
    RET --> ST["Sentence Transformers<br/>paraphrase-multilingual-MiniLM-L12-v2 (384-d)"]
    RET --> FAISS[("FAISS IndexFlatIP + Metadata JSON<br/>1,434 Chunks · Page-Preserved")]
    RAG -->|"ChatGroq (langchain-groq) when GROQ_API_KEY set & score >= 0.25"| GROQ["Groq API<br/>(GROQ_MODEL=openai/gpt-oss-120b)"]
```

## Core Design Principles

1. **Two Independent Decision Systems**
   - **Discovery + Eligibility Engine** (`discovery_service.py` + `eligibility_engine.py`) has zero LLM dependencies. Every eligibility verdict comes strictly from three-valued (`PASS` / `FAIL` / `UNKNOWN`) recursive evaluation of `LeafRule` and nested `RuleGroup` (`ALL` / `ANY`) nodes stored in SQLite.
   - **RAG Assistant (`Ask SchemeSaathi`)** (`rag_service.py` + `retrieval_service.py`) retrieves official PDF passages and uses **Groq (`ChatGroq`)** solely for grounded explanation and bilingual synthesis.

2. **Discovery-First -> Follow-Up Eligibility**
   - Users enter only their **State of residence** (plus 4 optional fields: Age, Category, Student status, Annual income).
   - Selecting any scheme for **Check Eligibility** inspects its rule tree with three-valued logic and renders **only unresolved scheme-specific fields** from `FIELD_REGISTRY`—never asking answered questions or failing branches of satisfied `ANY` groups.

3. **Frontend–Backend Separation & Distinct Error Classification**
   - Streamlit (`app/frontend/`) never imports SQLite, FAISS, PyTorch, or `groq` / `langchain-groq`.
   - `SchemeSaathiClient` (`app/frontend/api_client.py`) differentiates `ConnectError` (`5s` connect), `TimeoutException` (`35s` read), `RequestError`, invalid JSON, and HTTP 4xx/5xx statuses, while `RAGService` maps Groq `429`, `401/403`, `404`, `400`, `413`, timeouts, and `5xx` errors cleanly while preserving retrieved citations.

4. **Privacy-First Defaults**
   - No Aadhaar, bank account numbers, passwords, or certificate IDs are ever collected.
   - Profiles stay strictly in `st.session_state`, never persisted to SQLite and never forwarded to Groq.
