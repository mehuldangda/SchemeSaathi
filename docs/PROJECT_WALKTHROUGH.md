# SchemeSaathi Project Walkthrough

A file-by-file map of how SchemeSaathi works from raw document ingestion to the Streamlit user interface.

## 1. Configuration & Data Provenance
- `app/backend/config.py`: `Settings` (Pydantic BaseSettings) reads `.env` for `GEMINI_API_KEY`, `GEMINI_MODEL`, `EMBEDDING_MODEL`, `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K_RETRIEVAL`, and storage paths.
- `data/metadata/schemes_manifest.json`: Master registry of all 22 Central and Rajasthan schemes, their official URLs, `verification_status`, `documents_checklist`, and structured `eligibility_rules`. Built and validated by `app/ingestion/build_manifest.py`.

## 2. Document Ingestion & Vector Indexing
1. **Download**: `app/ingestion/download_official_docs.py` downloads official PDFs and HTML pages from `scholarships.gov.in`, `hte.rajasthan.gov.in`, and `sje.rajasthan.gov.in` into `data/raw_documents/`.
2. **Extract**:
   - `app/ingestion/extractors/pdf_extractor.py` (`extract_pdf_pages`) reads PDFs page-by-page with PyMuPDF (`import pymupdf`) and records scanned/empty pages.
   - `app/ingestion/extractors/html_extractor.py` (`extract_html_sections`) cleans HTML via BeautifulSoup (`lxml`) and splits by heading with `page_number=None`.
3. **Clean & Chunk**: `app/ingestion/cleaner.py` + `app/ingestion/chunking.py` (`chunk_segments`) split each page/section independently via LangChain's `RecursiveCharacterTextSplitter` so metadata and `page_number` are never lost.
4. **Embed & Persist FAISS**: `app/ingestion/embeddings.py` (`EmbeddingModel`) generates normalized vectors; `app/ingestion/build_vector_index.py` builds `data/vector_store/index.faiss` + `chunks_metadata.json` + `index_manifest.json`.

## 3. SQLite Database & Eligibility Engine
- `app/backend/database/db.py`: Defines `schemes` and `source_documents` tables.
- `app/backend/database/seed.py`: Validates `schemes_manifest.json` against `SchemeDetail` and seeds `data/processed/schemesaathi.db`.
- `app/backend/services/scheme_service.py`: Reads filtered scheme summaries and full details from SQLite.
- `app/backend/services/eligibility_engine.py`: Evaluates `UserProfile` against `LeafRule` and `RuleGroup` (`ALL`/`ANY`) deterministically (`evaluate_scheme`, `evaluate_all_schemes`), outputting `PASS`/`FAIL`/`UNKNOWN` per rule and one of the 4 official outcomes.

## 4. FastAPI Backend & RAG Flow
- `app/backend/main.py`: Creates the FastAPI app, seeds SQLite on startup if needed, and loads FAISS metadata.
- `app/backend/api/routes.py`: Exposes `/health`, `/schemes`, `/schemes/{scheme_id}`, `/eligibility/evaluate`, `/schemes/compare`, `/retrieval/search`, and `/chat/ask`.
- `app/backend/services/retrieval_service.py`: Loads `index.faiss` + `chunks_metadata.json` and runs metadata-filtered similarity search.
- `app/prompts/rag_prompts.py`: Defines the grounded bilingual (English/Hindi) system prompt with prompt-injection defense.
- `app/backend/services/rag_service.py`: Runs retrieval -> checks `MIN_EVIDENCE_SCORE` -> builds genuine `Citation` objects -> invokes `ChatGoogleGenerativeAI` via LangChain (or falls back cleanly when `GEMINI_API_KEY` is missing or rate-limited).

## 5. Streamlit Frontend
- `app/frontend/api_client.py`: `SchemeSaathiClient` sends HTTP requests to FastAPI via `httpx`.
- `app/frontend/streamlit_app.py`: Configures `st.navigation` with `st.Page` across 6 pages in `app/frontend/app_pages/`:
  - `home.py`: Landing page, health metrics, and "Find Relevant Schemes" CTA.
  - `find_schemes.py`: Renders `profile_form.py`, posts to `/eligibility/evaluate`, displays metrics, filters, and `scheme_cards.py` breakdowns.
  - `scheme_details.py`: Overview, eligibility, deadlines, interactive document checklist (`officially_required` / `conditional` / `unconfirmed`), and provenance.
  - `ask_assistant.py`: Chat UI (`st.chat_message`, `st.chat_input`, `st.pills` suggestions) calling `/chat/ask` and rendering verifiable citations.
  - `compare_schemes.py`: Side-by-side table from `/schemes/compare`.
  - `about.py`: Explains the hybrid architecture, privacy guarantees, and official portals.
