# SchemeSaathi Codebase Walkthrough

File-by-file map of the complete SchemeSaathi implementation from PDF ingestion through FastAPI and Streamlit.

## 1. Configuration & Provenance
- `app/backend/config.py`: `Settings` loads `.env` (`GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_TIMEOUT_SECONDS`, `GROQ_MAX_TOKENS`, `GROQ_TEMPERATURE`, `EMBEDDING_MODEL`, `BACKEND_URL`, `PORT`, `API_PORT`, `CORS_ALLOWED_ORIGINS`, storage paths).
- `app/ingestion/build_manifest.py`: Validates 19 active verified schemes and writes `data/metadata/schemes_manifest.json`.
- `data/metadata/excluded_schemes_audit.json`: Audit manifest explaining 3 excluded Rajasthan SJE schemes and 1 scanned FAQ archived in `data/archived_documents/`.

## 2. PDF Ingestion & Vector Index
- `app/ingestion/extractors/pdf_extractor.py`: Extracts text page-by-page using PyMuPDF (`import pymupdf`) while flagging empty/scanned pages.
- `app/ingestion/cleaner.py`: NFKC normalization keeping Devanagari and `₹`.
- `app/ingestion/chunking.py`: LangChain `RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)` per page -> **1,434 chunks**.
- `app/ingestion/embeddings.py`: Wraps `paraphrase-multilingual-MiniLM-L12-v2` (384-d L2-normalized vectors).
- `app/ingestion/build_vector_index.py`: Persists `data/vector_store/index.faiss` (`IndexFlatIP`), `chunks_metadata.json`, and `index_manifest.json`.

## 3. SQLite, Discovery, Eligibility & Groq RAG (`app/backend/`)
- `database/db.py` & `database/seed.py`: `schemes` & `source_documents` DDL + manifest seeder (`data/processed/schemesaathi.db`).
- `schemas/profile.py`, `schemas/scheme.py`, `schemas/chat.py`: Pydantic v2 schemas for profiles, rules, discovery buckets, follow-up field specs, and Groq chat statuses.
- `services/eligibility_engine.py`: Pure-Python `LeafRule` & `RuleGroup` (`ALL`/`ANY`) evaluator with 9 safe operators.
- `services/field_registry.py`: Maps all 12 verified rule fields to user-friendly follow-up UI controls (`FIELD_REGISTRY`).
- `services/discovery_service.py`: Three-valued recursive tree walker (`collect_unresolved_fields`, `discover_schemes`, `check_single_scheme`).
- `services/retrieval_service.py`: Cached FAISS search with scheme/level metadata filtering.
- `services/rag_service.py` & `app/prompts/rag_prompts.py`: `RAGService` coordinating FAISS search, `MIN_EVIDENCE_SCORE=0.25`, `ChatGroq` via `langchain-groq`, bounded retry loop, typed error mapping, and deterministic `Citation` synthesis.
- `main.py` & `api/routes.py`: FastAPI lifecycle & 9 REST endpoints.

## 4. Streamlit UI & Assets (`app/frontend/`)
- `assets/`: Custom `schemesaathi_logo.svg`, `schemesaathi_logo.png`, `schemesaathi_favicon_64.png`, `schemesaathi_favicon.ico`.
- `site_config.py`: Page title (`SchemeSaathi | Government Scheme Assistant`), asset paths, author footer metadata (`Mehul Dangda`), and official portal links.
- `components/styles.py`: Light & Dark design tokens + multi-viewport CSS (`360px`–`1440px`).
- `components/layout.py`: Top brand + Light/Dark theme switch bar, headers, disclaimer, and author footer.
- `api_client.py`: `SchemeSaathiClient` (`httpx.Timeout(connect=5.0, read=35.0)`) with distinct timeout/connect/network/HTTP/payload error classification.
- `components/profile_form.py`: Compact Discovery-First form (State + 4 optional fields) and dynamic `render_followup_questions_form()`.
- `components/scheme_cards.py`: Categorized discovery cards, wrapped HTML rule tables, inline detail + interactive Document Checklist, and source citations.
- `app_pages/`: `home.py`, `find_schemes.py` (Discovery + inline Check Eligibility), `ask_assistant.py` (10 verified FAQ chips + `"Show more"` + Groq RAG chat), `compare_schemes.py`.
