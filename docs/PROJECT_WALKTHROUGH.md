# SchemeSaathi Codebase Walkthrough

A file-by-file trace of how SchemeSaathi ingests official PDFs, evaluates eligibility deterministically, serves REST APIs, and renders the Streamlit interface.

## 1. Configuration & Provenance Registry
- **`app/backend/config.py`**: `Settings` (`pydantic_settings.BaseSettings`) reads `.env` and environment variables (`GEMINI_API_KEY`, `GEMINI_MODEL`, `BACKEND_URL`, `PORT`/`API_PORT`, `CORS_ALLOWED_ORIGINS`, `EMBEDDING_MODEL`, `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K_RETRIEVAL`).
- **`app/ingestion/build_manifest.py`**: Defines and validates all **19 active verified schemes** and **33 source PDFs**, writing `data/metadata/schemes_manifest.json`.
- **`data/metadata/excluded_schemes_audit.json`**: Records the 3 excluded scanned-PDF Rajasthan schemes and 1 scanned NMMSS FAQ archived in `data/archived_documents/`.

## 2. PDF Ingestion & Vector Store
- **`app/ingestion/download_official_docs.py`**: Fetches official PDFs into `data/raw_documents/`.
- **`app/ingestion/cleaner.py`**: `clean_extracted_text()` applies NFKC normalization while keeping Devanagari script and `₹` symbols intact.
- **`app/ingestion/extractors/pdf_extractor.py`**: `extract_pdf_pages()` extracts text page-by-page with PyMuPDF (`import pymupdf`), recording 1-based `page_number` and flagging image-only scanned pages.
- **`app/ingestion/chunking.py`**: `chunk_segments()` splits each page independently using `RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)`.
- **`app/ingestion/embeddings.py`**: `EmbeddingModel` wraps `paraphrase-multilingual-MiniLM-L12-v2` (384 dims) with `normalize_embeddings=True` and Windows `HF_HUB_DISABLE_XET=1` protection.
- **`app/ingestion/build_vector_index.py`**: Builds `data/vector_store/index.faiss` (`IndexFlatIP`), `chunks_metadata.json`, and `index_manifest.json` (1,434 chunks).

## 3. SQLite Database & Business Logic (`app/backend/`)
- **`database/db.py` & `database/seed.py`**: Defines `schemes` and `source_documents` tables and seeds `data/processed/schemesaathi.db`.
- **`schemas/profile.py`, `schemas/scheme.py`, `schemas/chat.py`**: Pydantic v2 schemas for user profiles (including `sync_student_status` & `"Prefer not to say"` normalization), nested rules, citations, and requests/responses.
- **`services/scheme_service.py`**: Queries SQLite for scheme summaries, full details, and side-by-side comparisons.
- **`services/eligibility_engine.py`**: Pure-Python deterministic evaluator (`evaluate_scheme`, `evaluate_all_schemes`) handling `PASS`, `FAIL`, `UNKNOWN`, 9 comparison operators, and nested `ALL`/`ANY` groups.
- **`services/retrieval_service.py`**: Loads FAISS + metadata once (`@lru_cache`), applies metadata filtering (`scheme_id`, `government_level`), and returns top-K `RetrievedChunk` matches.
- **`app/prompts/rag_prompts.py` & `services/rag_service.py`**: Builds the bilingual grounded prompt, checks `MIN_EVIDENCE_SCORE = 0.25`, builds genuine citations from chunk metadata, and invokes `ChatGoogleGenerativeAI` via LangChain (falling back cleanly on missing keys or quota errors).
- **`main.py` & `api/routes.py`**: FastAPI entry point (with CORS and startup SQLite reset/seeding) exposing `/health`, `/schemes`, `/schemes/{scheme_id}`, `/eligibility/evaluate`, `/schemes/compare`, `/retrieval/search`, and `/chat/ask`.

## 4. Streamlit Frontend (`app/frontend/`)
- **`streamlit_app.py`**: Configures page metadata, injects CSS (`components/styles.py`), and defines the 4-tab top navigation (`Home`, `Find Schemes`, `Ask SchemeSaathi`, `Compare Schemes`).
- **`site_config.py` & `components/layout.py`**: Shared page headers, educational disclaimer, and verified author footer (`Mehul Dangda`).
- **`api_client.py`**: `SchemeSaathiClient` (`httpx`) resolving `BACKEND_URL` from environment variables or `st.secrets`.
- **`components/profile_form.py`**: Progressive-disclosure profile form (5 core fields + conditional/optional expanders + Edit/Reset controls).
- **`components/scheme_cards.py`**: Outcome badges, color-coded rule breakdown HTML tables, inline `render_scheme_detail_view()` (overview + interactive Document Checklist), and expandable source citations.
- **`app_pages/home.py`, `find_schemes.py`, `ask_assistant.py`, `compare_schemes.py`**: Thin presentation pages calling `SchemeSaathiClient`.
