# SchemeSaathi Architecture

SchemeSaathi is built on a clean separation of concerns between presentation (Streamlit), API coordination (FastAPI), deterministic rule evaluation (Eligibility Engine), structured persistence (SQLite), and evidence-grounded Q&A (RAG Pipeline + FAISS + Gemini API).

## System Architecture Diagram

```
+-------------------------------------------------------------------+
|                     Streamlit Frontend (Port 8501)                |
|  app/frontend/streamlit_app.py -> app_pages/                      |
|   - Home, Find schemes, Scheme details, Ask SchemeSaathi,         |
|     Compare schemes, How it works                                 |
|  Session-only non-PII profile in st.session_state                 |
+-------------------------------------------------------------------+
                                  |
                         HTTP REST (JSON)
                    app/frontend/api_client.py
                                  |
                                  v
+-------------------------------------------------------------------+
|                      FastAPI Backend (Port 8000)                  |
|  app/backend/main.py + app/backend/api/routes.py                  |
|  Pydantic v2 validation (app/backend/schemas/*.py)                |
+-------------------------------------------------------------------+
                 |                               |
                 v                               v
+--------------------------------+   +------------------------------+
|  Rule-Based Eligibility Engine |   |     RAG Pipeline Service     |
|  eligibility_engine.py         |   |  rag_service.py              |
|  - Zero LLM dependency         |   |  - retrieval_service.py      |
|  - LeafRule & RuleGroup        |   |  - SentenceTransformer       |
|    (ALL / ANY)                 |   |    (multilingual MiniLM)     |
|  - PASS / FAIL / UNKNOWN       |   |  - FAISS IndexFlatIP         |
|  - Boundary & missing checks   |   |  - LangChain prompt + Gemini |
+--------------------------------+   +------------------------------+
                 |                               |
                 v                               v
+--------------------------------+   +------------------------------+
|        SQLite Database         |   |     Persistent Vector Store  |
|  data/processed/schemesaathi.db|   |  data/vector_store/          |
|  - schemes table               |   |  - index.faiss               |
|  - source_documents table      |   |  - chunks_metadata.json      |
+--------------------------------+   +------------------------------+
```

## Key Architectural Decisions

1. **Two Independent Decision Systems**:
   - **Rule-Based Eligibility Engine** (`app/backend/services/eligibility_engine.py`) evaluates structured criteria stored in SQLite (`eligibility_rules_json`). The LLM never determines whether a user qualifies.
   - **RAG Assistant** (`app/backend/services/rag_service.py`) retrieves official government document chunks and generates plain-language explanations with citations.

2. **Strict Separation of Frontend and Backend**:
   - Streamlit (`app/frontend/`) never directly imports SQLite, FAISS, or Gemini SDKs. Every operation flows through `SchemeSaathiClient` (`app/frontend/api_client.py`) to FastAPI endpoints (`GET /schemes`, `POST /eligibility/evaluate`, `POST /chat/ask`, `POST /schemes/compare`, `GET /retrieval/search`).
   - This makes the backend testable with `httpx`/`TestClient` and compatible with Postman or any future web/mobile client.

3. **Separate Vector Index and Metadata Store**:
   - FAISS (`index.faiss`) stores only normalized 384-dimensional float32 vectors (`IndexFlatIP`).
   - Full chunk text, `scheme_id`, `source_document`, `official_source_url`, `page_number`, and `section` live in `data/vector_store/chunks_metadata.json`, indexed by integer position matching FAISS vector IDs.

4. **Privacy by Design**:
   - `UserProfile` (`app/backend/schemas/profile.py`) never includes Aadhaar, bank account numbers, passwords, or certificate IDs.
   - Profiles stay in browser `st.session_state` only and are never persisted to SQLite or sent to Gemini.
