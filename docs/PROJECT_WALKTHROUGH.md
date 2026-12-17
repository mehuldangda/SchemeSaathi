# SchemeSaathi Codebase Walkthrough

## 1. Configuration & Provenance
- `app/backend/config.py`: Loads `GROQ_API_KEY`, `GROQ_MODEL`, `BACKEND_URL`, `PORT`, `CORS_ALLOWED_ORIGINS`, `EMBEDDING_MODEL`, chunk sizes, and paths from `.env`.
- `app/ingestion/build_manifest.py` & `data/metadata/`: Defines 19 verified schemes and logs excluded scanned entries in `excluded_schemes_audit.json`.

## 2. PDF Ingestion & Vector Index
- `app/ingestion/extractors/pdf_extractor.py`: Extracts text page-by-page using PyMuPDF (`page_number`) and records scanned/empty pages.
- `app/ingestion/cleaner.py` & `chunking.py`: Normalizes text and creates **1,434** page-preserved chunks (`800` / `150`).
- `app/ingestion/embeddings.py` & `build_vector_index.py`: Encodes 384-d vectors via Sentence Transformers and saves `index.faiss` and `chunks_metadata.json`.

## 3. SQLite, Discovery, Eligibility & RAG (`app/backend/`)
- `database/db.py` & `seed.py`: Creates `schemes` and `source_documents` SQLite tables and seeds `schemesaathi.db`.
- `schemas/profile.py`, `scheme.py`, `chat.py`: Pydantic v2 models for profiles, rules, discovery buckets, follow-up specs, and chat responses.
- `services/eligibility_engine.py`: Pure-Python evaluator (`PASS` / `FAIL` / `UNKNOWN`) across 9 operators and `ALL`/`ANY` groups.
- `services/field_registry.py` & `discovery_service.py`: Maps 12 rule fields to follow-up inputs and walks unresolved `UNKNOWN` branches.
- `services/retrieval_service.py` & `rag_service.py`: FAISS search + evidence threshold + LangChain `ChatGroq` chain + typed error handling + deterministic citations.
- `api/routes.py` & `main.py`: FastAPI application serving 9 REST endpoints.

## 4. Streamlit Frontend (`app/frontend/`)
- `assets/` & `site_config.py`: Custom SVG/PNG/ICO brand logo/favicon, page title, official portals, author footer.
- `components/styles.py` & `layout.py`: Light/Dark design tokens, responsive layout rules, top brand/theme bar, and footer.
- `api_client.py`: `SchemeSaathiClient` wrapping REST calls over HTTPX with distinct connect/timeout/HTTP errors.
- `components/profile_form.py` & `scheme_cards.py`: Minimal discovery form, dynamic follow-up form, discovery cards, condition tables, document checklists, and citations.
- `app_pages/`: `home.py`, `find_schemes.py`, `ask_assistant.py` (with 10 verified English FAQ prompts), and `compare_schemes.py`.
