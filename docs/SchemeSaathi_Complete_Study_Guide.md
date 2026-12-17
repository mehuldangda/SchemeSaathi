# SchemeSaathi — Complete B.Tech Project Study Guide

**Project:** SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant  
**Author:** Mehul Dangda (B.Tech IT Undergrad · SKIT Jaipur)  
**Repository:** https://github.com/mehuldangda/SchemeSaathi  
**Stack:** Python 3.11 · Streamlit · FastAPI · Pydantic v2 · SQLite · LangChain (`langchain-groq`) · Groq API · Sentence Transformers · FAISS · PyMuPDF · Pytest

---

## Table of Contents

1. Chapter 1 — Project Overview  
2. Chapter 2 — Python Architecture (Frontend, Backend, FastAPI, Streamlit, REST, Pydantic)  
3. Chapter 3 — Database (SQLite vs MySQL & Coexistence with FAISS)  
4. Chapter 4 — Discovery-First & Deterministic Eligibility Engine  
5. Chapter 5 — Document Processing & PDF Extraction  
6. Chapter 6 — Embeddings & Multilingual Semantic Search  
7. Chapter 7 — FAISS Vector Search  
8. Chapter 8 — RAG Pipeline & LangChain Integration  
9. Chapter 9 — Groq API Integration (`ChatGroq`, Model Selection, Error Handling)  
10. Chapter 10 — End-to-End RAG Question Lifecycle  
11. Chapter 11 — Testing & Retrieval Evaluation  
12. Chapter 12 — Deployment & Hosting Architecture  
13. Chapter 13 — Complete Codebase Walkthrough  

---

## Chapter 1 — Project Overview

### 1.1 What is SchemeSaathi?
SchemeSaathi is a full-stack CivicTech platform designed to help students and citizens discover relevant Central Government and Rajasthan State schemes, complete targeted eligibility checks deterministically, inspect required document checklists, compare schemes side-by-side, and ask English or Hindi questions grounded in official government PDFs via FAISS and Groq API.

### 1.2 Problem Statement & Why It Was Built
Discovering welfare schemes fails citizens on three fronts: circulars are scattered across separate portals (`scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`), eligibility rules hide strict numeric cutoffs inside multi-page PDFs, and ordinary AI chatbots hallucinate income limits or falsely tell users they qualify when required fields are blank. SchemeSaathi separates **rule evaluation** (pure Python) from **explanatory Q&A** (FAISS + Groq).

### 1.3 Main Features
- **Discovery-First Workflow:** Enter only your State of residence (plus optional Age, Category, Student status, Annual income) to categorize all **19 active schemes** into *Matches Your Profile*, *May Apply — More Details Needed*, *Not Eligible*, or *Unable to Assess*.
- **Targeted Follow-Up Questions:** Selecting any scheme asks **only** its unresolved criteria from `FIELD_REGISTRY`.
- **Ask SchemeSaathi (Groq + FAISS RAG):** Bilingual English/Hindi Q&A with 10 clickable FAQ chips, typed Groq error handling, and verifiable PDF page citations.
- **Scheme Comparison, Document Checklists, Light/Dark Theme & Responsive UI:** Verified across 6 viewports (`360px` to `1440px`) with a custom SVG/PNG/ICO brand identity.

### 1.4 30-Second & 2-Minute Explanations

**30-Second Pitch:**  
> "SchemeSaathi is a CivicTech platform I built with FastAPI and Streamlit covering 19 Central and Rajasthan schemes across 33 official PDFs. Rather than letting an AI chatbot guess eligibility, it uses a Discovery-First deterministic rule engine with PASS/FAIL/UNKNOWN logic and asks follow-up questions only when needed. For descriptive Q&A, it retrieves page-preserved chunks from FAISS using 384-d multilingual embeddings and generates bilingual cited answers through Groq API."

**2-Minute Interview Walkthrough:**  
> "Standard chatbots struggle on government schemes because they mix up thresholds across years and approve users even when details are missing. In SchemeSaathi, users start with a minimal form—just State and optional demographics—so they immediately discover potentially relevant schemes via our `/eligibility/discover` endpoint without form fatigue. When they pick a scheme like AICTE Pragati, a recursive three-valued ALL/ANY rule walker identifies only the unresolved fields—such as gender and technical degree status—without re-asking answered fields or irrelevant branches. Separately, Ask SchemeSaathi runs a bilingual RAG pipeline: Sentence Transformers embeds queries locally into 384-d normalized vectors, FAISS retrieves matching chunks from 1,434 indexed PDF passages, and LangChain calls Groq (`ChatGroq`) with prompt-injection guards and strict PDF page citations—degrading gracefully to raw excerpts if Groq is unconfigured or rate-limited."

---

## Chapter 2 — Python Architecture

```
+-------------------------------------------------------------------+
|  Streamlit Frontend (:8501) — app/frontend/                       |
|  4 Tabs · Custom Logo + Top-Right Light/Dark Toggle               |
|  Discovery-First UI · FAQ Chips · Session-only state              |
+---------------------------------+---------------------------------+
                                  | HTTP REST JSON (httpx · 5s connect / 35s read)
                                  | Differentiates Connect / Timeout / HTTP / Payload errors
                                  v
+-------------------------------------------------------------------+
|  FastAPI Backend (:8000) — 9 REST Endpoints + Pydantic v2 + CORS  |
+-----------------+-------------------------------+-----------------+
                  |                               |
                  v                               v
+---------------------------------+   +-----------------------------+
| Discovery + Eligibility Engine  |   | RAG Pipeline (rag_service)  |
| discovery_service + field_reg   |   | SentenceTransformers +      |
| Pure Python · PASS/FAIL/UNKNOWN |   | FAISS (1,434 chunks) +      |
| SQLite (19 schemes, 33 PDFs)    |   | LangChain + ChatGroq API    |
+---------------------------------+   +-----------------------------+
```

### 2.1 FastAPI (Backend REST Framework)
1. **What it is:** A modern Python framework for building validated HTTP APIs from Python type hints.
2. **Why we used it:** Decouples heavy PyTorch/FAISS/SQLite/Groq processing from UI reruns and exposes testable REST contracts.
3. **How it works:** Incoming requests hit route functions (`app/backend/api/routes.py`), Pydantic validates payloads, dependency injection provides cached services (`get_scheme_service`, `get_retrieval_service`, `get_rag_service`), and JSON serializes responses.
4. **Where used:** `app/backend/main.py` and `app/backend/api/routes.py` (9 endpoints).
5. **Alternatives:** Flask, Django REST Framework, Express.js.
6. **Why chosen:** Built-in Pydantic v2 validation and automatic OpenAPI `/docs` eliminate manual validation boilerplate cleanly compared to Flask while avoiding Django's monolith overhead.
7. **Practical example:** `POST /eligibility/check/central-aicte-pragati-degree` validates `UserProfile` automatically and returns `missing_fields: ["gender", "education_level"]`.
8. **Interview explanation:** *"FastAPI acts as our validated API boundary separating UI presentation from AI and rule engines, giving us automatic HTTP 422 schema checks and Postman-compatible OpenAPI endpoints."*

### 2.2 Streamlit (Frontend) & HTTPX Request Lifecycle
1. **What it is:** A reactive Python web UI framework paired with `httpx` HTTP REST communication (`api_client.py`).
2. **Why we used it:** Builds responsive multi-page forms, theme toggles, FAQ buttons, and chat interfaces in Python while keeping backend separation intact.
3. **How it works:** Every interaction reruns the current page script while persisting profile drafts, chat messages, and Light/Dark preference inside `st.session_state`. `SchemeSaathiClient` sends `GET` (reads: `/health`, `/schemes`, `/retrieval/search`) or `POST` (body payloads: `/eligibility/discover`, `/eligibility/check/{id}`, `/chat/ask`, `/schemes/compare`).
4. **Where used:** `app/frontend/streamlit_app.py`, `api_client.py`, `app_pages/`, `components/`.
5. **Alternatives:** React + TypeScript + Vite, Next.js, Gradio.
6. **Why chosen:** Enables rapid CivicTech UI iteration without maintaining a separate Node frontend toolchain, while preserving a clean REST boundary if a React client is ever added later.
7. **Practical example:** Clicking `Dark mode` updates `st.session_state["ui_theme"]`, triggers `st.rerun()`, and injects dark CSS design tokens across all cards, chat boxes, and tables.
8. **Interview explanation:** *"Streamlit stays strictly a presentation client communicating via `httpx` over `BACKEND_URL`, classifying connect vs. read timeout vs. HTTP errors accurately so Groq latency never looks like a dead backend."*

### 2.3 Pydantic v2
1. **What it is:** Runtime type parsing, range validation, and settings management (`BaseModel`, `BaseSettings`).
2. **Why we used it:** Sanitizes UI strings (`"Prefer not to say"` -> `None`), enforces bounds (`age 0..120`), and loads `.env` cleanly (`Settings`).
3. **How it works:** Decorated `@field_validator` and `@model_validator` hooks normalize payloads before services run.
4. **Where used:** `app/backend/schemas/` and `app/backend/config.py`.
5. **Alternatives:** Marshmallow, manual dict checks, Python `dataclasses`.
6. **Why chosen:** Native FastAPI integration, zero-boilerplate JSON schema generation, and strict validation guarantees.
7. **Practical example:** `UserProfile` rejects `age=200` with HTTP 422 and syncs `is_student=True` to `education_status="Enrolled / Studying"` automatically.
8. **Interview explanation:** *"Pydantic enforces strict data contracts at runtime and converts 'Prefer not to say' inputs into explicit `None` values so missing details become `UNKNOWN`, never `PASS`."*

---

## Chapter 3 — Database (SQLite)

1. **What it is:** Serverless relational SQL engine stored in `data/processed/schemesaathi.db` (`136.0 KB`).
2. **Why we used it:** Stores structured metadata, interactive document checklists, official URLs, and nested JSON rule trees for all **19 active schemes** and **33 source PDFs**.
3. **How it works:** `init_db()` (`app/backend/database/db.py`) creates `schemes` and `source_documents` tables with foreign keys (`ON DELETE CASCADE`) and `CHECK` constraints; `seed_database(reset=True)` loads `schemes_manifest.json` on FastAPI startup.
4. **Where used:** `app/backend/database/db.py`, `seed.py`, and `services/scheme_service.py`.
5. **Alternatives:** MySQL, PostgreSQL, MongoDB.
6. **Why chosen (SQLite vs. MySQL):** For 19 curated, read-heavy records, SQLite runs embedded with zero external daemon or credentials while supporting strict SQL queries and foreign keys.
7. **Practical example:** `GET /schemes?government_level=State` executes parameterized SQL (`WHERE government_level = ?`) returning the 3 verified Rajasthan schemes safely against SQL injection.
8. **Interview explanation:** *"We keep SQLite for exact structured scheme records and eligibility rule JSON alongside FAISS for dense PDF retrieval—each database solves the workload it excels at."*

---

## Chapter 4 — Discovery-First & Deterministic Eligibility Engine

### 4.1 Discovery-First & Partial Profile Evaluation
Asking 12+ questions upfront discourages users. Discovery First collects **State of residence** (plus *"Central Schemes Only"*) and 4 genuinely optional fields (**Age**, **Social category**, **Student status**, **Annual family income**—never converting blank income to `0`). `discover_schemes()` (`app/backend/services/discovery_service.py`) evaluates every scheme with three-valued logic and sorts them without arbitrary scores into:
- **Matches Your Profile** (all mandatory rules `PASS`)
- **May Apply — More Details Needed** (overall rule tree `UNKNOWN`, zero failures, lists exact unresolved fields)
- **Not Eligible / Does Not Match** (mandatory rule `FAIL`, collapsed cleanly in UI)
- **Unable to Assess** (official rules incomplete/unverified—asks zero personal questions)

### 4.2 Deterministic Engine, Operators & Three-Valued `ALL`/`ANY` Logic
`app/backend/services/eligibility_engine.py` has **zero LLM imports** and **zero `eval()`**.
- **9 Operators:** `equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`.
- **Leaf Evaluation:** Unverified rule (`verified=False`) -> `UNKNOWN`; blank/`None` user input -> `UNKNOWN`; numeric/string comparison -> `PASS` or `FAIL`.
- **Recursive `ALL`/`ANY`:**
  - `ALL`: `FAIL` if any child fails -> else `UNKNOWN` if any child is `UNKNOWN` -> else `PASS`.
  - `ANY`: `PASS` if any child passes -> else `UNKNOWN` if any child is `UNKNOWN` -> else `FAIL`.

### 4.3 Field Registry & Targeted Follow-Up Resolution (`FIELD_REGISTRY`)
`app/backend/services/field_registry.py` maps all **12 verified rule fields** (`state`, `age`, `social_category`, `annual_family_income`, `education_status`, `education_level`, `gender`, `previous_exam_percentage`, `has_disability`, `disability_percentage`, `is_orphan_or_single_parent_child`, `is_ward_of_beedi_cine_mine_worker`) to typed UI widgets (`select`, `boolean`, `number_int`, `number_float`). `collect_unresolved_fields()` skips `PASS`/`FAIL` branches so **resolved `ANY` branches never trigger irrelevant questions**.

**Practical AICTE Pragati Example:** Discovering with State + Student + Income shows AICTE Pragati Degree under *May Apply* (`missing: ['gender', 'education_level']`). Answering `Male` immediately marks it *Not Eligible*; answering `Female` advances to asking only `education_level` and reminds users that AICTE institute approval is verified at DTE/college level.

---

## Chapter 5 — Document Processing & PDF Extraction

### 5.1 PyMuPDF (`import pymupdf`) & Scanned-PDF Policy
1. **What it is:** High-speed C++/Python PDF library for page-level text extraction.
2. **Why we used it:** Extracts embedded text per 1-based page (`page_number`) and spots image-only scanned PDFs (`< 20` cleaned chars) immediately.
3. **How it works:** `extract_pdf_pages()` (`app/ingestion/extractors/pdf_extractor.py`) iterates page-by-page, cleans via NFKC (`cleaner.py` keeping Devanagari + `₹`), and builds `ExtractedSegment(text, page_number, section)`.
4. **Where used:** `app/ingestion/extractors/pdf_extractor.py` & `app/ingestion/build_vector_index.py`.
5. **Alternatives:** `pypdf`/`PyPDF2`, `pdfplumber`, cloud OCR (`Textract`), Tesseract OCR.
6. **Why chosen:** Much faster/cleaner than `pypdf`; when auditing revealed 3 Rajasthan SJE PDFs were image scans (0 text chars), excluding them cleanly into `data/metadata/excluded_schemes_audit.json` preserved 100% factual accuracy without introducing noisy OCR or HTML scraping (`beautifulsoup4` was removed once 100% of verified active schemes used official PDFs).
7. **Practical example:** `chunk_segments()` (`app/ingestion/chunking.py`) splits each page independently with LangChain `RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)` yielding **1,434 chunks across 33 PDFs** with intact `page_number`.
8. **Interview explanation:** *"PyMuPDF extracts text page-by-page so chunking never blurs page boundaries, and its empty-page check caught 3 scanned state circulars that we audited and excluded instead of guessing."*

---

## Chapter 6 — Embeddings & Multilingual Semantic Search

### 6.1 Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`)
1. **What it is:** Deep-learning encoder turning sentences into dense **384-dimensional** semantic vectors.
2. **Why we used it:** Bridges English PDF circulars and English/Hindi queries ("छत्रवृत्ति आय सीमा" -> English income rule paragraphs).
3. **How it works:** `EmbeddingModel` (`app/ingestion/embeddings.py`) computes unit L2-normalized (`normalize_embeddings=True`) float32 embeddings locally offline (`local_files_only=True` fallback to hub).
4. **Where used:** `app/ingestion/embeddings.py`, `build_vector_index.py`, `retrieval_service.py`.
5. **Alternatives:** English-only `all-MiniLM-L6-v2`, heavier `bge-m3`, paid OpenAI `text-embedding-3-small`. (Note: **Groq does not generate our embeddings!**)
6. **Why chosen:** Compact (~470 MB), multilingual (50+ languages including Hindi & English), zero per-token cost, and already cached locally.
7. **Practical example:** Hindi query `eval_08` (*"बीड़ी श्रमिकों बच्चों छात्रवृत्ति आय सीमा"*) matches English Ministry of Labour PDF chunks inside the shared 384-d semantic space.
8. **Interview explanation:** *"Groq only handles chat generation; local multilingual MiniLM creates 384-d normalized vectors offline so English PDFs and Hindi questions live in one fast semantic vector space."*

---

## Chapter 7 — FAISS Vector Search

### 7.1 FAISS (`IndexFlatIP`)
1. **What it is:** Facebook AI Similarity Search library for millisecond nearest-neighbor vector search.
2. **Why we used it:** Ranks all **1,434 PDF chunks** offline inside `data/vector_store/` (`3.9 MB`) with exact cosine recall.
3. **How it works:** With unit-normalized vectors, `faiss.IndexFlatIP(384)` computes dot products identical to exact cosine similarity. Metadata stays separate in `chunks_metadata.json`; `RetrievalService` over-fetches `max(top_k*10, 50)` candidates when `scheme_id` / `government_level` filters apply.
4. **Where used:** `app/ingestion/build_vector_index.py` & `app/backend/services/retrieval_service.py`.
5. **Alternatives:** ChromaDB, Qdrant, Pinecone, pgvector.
6. **Why chosen:** Zero external DB daemon needed for 1,434 chunks (~2.2 MB vectors), exact recall (100% brute-force IP accuracy without HNSW approximation loss), and paired cleanly with SQLite.
7. **Practical example:** Searching `"income limit CSSS"` filtered to `central-pm-usp-csss` ranks Page 3 (`Rs. 4.5 lakh`) above noise in < 5 ms.
8. **Interview explanation:** *"FAISS stores pure 384-d vectors indexed 1:1 with `chunks_metadata.json`, giving us fast semantic retrieval alongside SQLite's exact relational rules."*

---

## Chapter 8 — RAG Pipeline & LangChain Integration

1. **What RAG & LangChain are:** RAG injects verified external text into LLM prompts at runtime; LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-groq`) stitches chunking, `ChatPromptTemplate`, `ChatGroq`, and `StrOutputParser` cleanly via LCEL (`prompt | llm | StrOutputParser()`).
2. **Hallucination & Prompt Injection Controls:**
   - Queries scoring `< MIN_EVIDENCE_SCORE (0.25)` skip LLM calls (`insufficient_evidence`).
   - Retrieved passages sit inside `<RETRIEVED_CONTEXT>` tags labeled strictly as **untrusted reference data** in `app/prompts/rag_prompts.py`.
   - Citations (`[Source N]`) are built deterministically in `_build_citations()` from FAISS chunk metadata—never generated freehand by Groq.

---

## Chapter 9 — Groq API Integration (`ChatGroq`)

### 9.1 Groq & `langchain-groq` Deep Dive
1. **What it is:** High-speed cloud LLM inference API powered by Groq LPU hardware, integrated cleanly via `ChatGroq` (`langchain-groq==1.2.1`, wrapping `groq==1.7.0`).
2. **Why Groq over Gemini:** Fast token throughput (~500 tokens/sec reported for `openai/gpt-oss-120b`), predictable OpenAI-compatible HTTP status semantics (`401`, `404`, `429`, `413`, `5xx`), generous `131,072`-token context window, and active production open-weight models (`openai/gpt-oss-120b` selected over `llama-3.3-70b-versatile` which Groq retired in August 2026). Configured via `GROQ_API_KEY` and `GROQ_MODEL`.
3. **How it works:** `RAGService` caches one `ChatGroq(model=..., api_key=..., temperature=0.1, max_tokens=1024, timeout=20.0, max_retries=0)` client per `(api_key, model_name)` so Streamlit reruns never recreate clients needlessly.
4. **Why Groq does NOT replace Sentence Transformers:** Groq focuses on fast LLM completion; keeping embeddings local (`MiniLM` + FAISS) keeps indexing self-contained, multilingual, deterministic, and offline without embedding API latency or rate-limit bottlenecks.
5. **Typed Error Handling & Bounded Retries:** Setting `max_retries=0` on `ChatGroq` avoids nested retry storms; `RAGService._invoke_with_bounded_retry()` retries **only** transient `429`/`5xx`/timeouts up to 2 times (`<= 3s` backoff respecting `Retry-After`), fails fast on `401/403`, `404`, `400`, `413`, and **always returns retrieved chunks + PDF citations (`llm_used=False`)** cleanly!

---

## Chapter 10 — End-to-End RAG Question Lifecycle

1. User clicks a FAQ chip (e.g., `[Scholarships] Who can apply for the PM-USP Central Sector Scholarship?`) or types Hindi/English text in `Ask SchemeSaathi`.
2. `SchemeSaathiClient.ask_assistant()` calls `POST /chat/ask` (`httpx` `5s` connect / `35s` read timeout).
3. `RAGService.ask()` enriches generic scheme pronouns (`SCHEME_REFERENTIAL_HINTS`), embeds the query via `MiniLM`, searches FAISS (`top_k=5`, optional `scheme_id`/`government_level`), and checks `chunks[0].score >= 0.25`.
4. If `GROQ_API_KEY` is present, `build_rag_prompt() | ChatGroq | StrOutputParser()` runs inside `_invoke_with_bounded_retry()`; otherwise returns `groq_not_configured` cleanly with real PDF excerpts.
5. `_build_citations()` builds deduplicated `Citation` cards rendered inside `Official sources & citations` in Streamlit.

---

## Chapter 11 — Testing & Retrieval Evaluation

- **Automated Pytest Suite (`pytest -v tests/`):** **29 tests** across 6 modules (`test_api.py`, `test_discovery.py`, `test_eligibility.py`, `test_frontend.py`, `test_ingestion.py`, `test_retrieval.py`, `test_schemes.py`), using `GenericFakeChatModel` and mocked errors (`429`, `401`, `404`, `400`, `413`, timeout, `503`), `TestClient`, and headless Streamlit `AppTest` (Light + Dark mode + follow-up view + `SchemeSaathiClient` connect vs. timeout error checks).
- **Retrieval Benchmark (`scripts/evaluate_retrieval.py` on 10 bilingual queries, `top_k=5`):** **`10/10` Hit@5 (`1.0`)**, **`MRR = 0.85`**. Remember: Hit@5 proves FAISS retrieves relevant scheme PDFs in top-5—it does **not** claim 100% end-to-end LLM accuracy.

---

## Chapter 12 — Deployment & Hosting Architecture

- **Measured Sizes:** Active PDFs `40,400.6 KB`; FAISS store `3,987.2 KB`; SQLite `136.0 KB`; PyTorch + MiniLM runtime ~700–900 MB RSS in FastAPI (`>= 2 GB RAM` recommended; Groq runs remotely over HTTPS, so only embeddings consume local RAM).
- **Topologies:** Windows `run.bat` / PowerShell local dev; `docker-compose.yml` (`backend :8000` + `frontend :8501`); `Dockerfile` single-container mode (`render.yaml` `starter` plan); **Streamlit Community Cloud** (frontend with `BACKEND_URL` secret only) + **Hugging Face Spaces 16 GB CPU** (backend holding `GROQ_API_KEY`).

---

## Chapter 13 — Complete Codebase Walkthrough

| File Path | Key Symbols | Responsibility |
|---|---|---|
| `app/backend/config.py` | `Settings`, `get_settings` | Loads `GROQ_API_KEY`, `GROQ_MODEL`, `BACKEND_URL`, `CORS_ALLOWED_ORIGINS`, paths |
| `app/backend/schemas/profile.py` | `UserProfile`, `DiscoveryResponse`, `SchemeCheckResponse` | Schema validation, `"Prefer not to say"` normalization, discovery models |
| `app/backend/services/eligibility_engine.py` | `evaluate_scheme`, `_evaluate_node`, `_compare_values` | Pure-Python recursive evaluator across 9 operators |
| `app/backend/services/field_registry.py` | `FIELD_REGISTRY`, `get_field_specs` | Human-friendly UI definitions for all 12 verified rule fields |
| `app/backend/services/discovery_service.py` | `discover_schemes`, `check_single_scheme`, `collect_unresolved_fields` | Discovery buckets + minimal follow-up field extraction |
| `app/backend/services/retrieval_service.py` | `RetrievalService.search` | Cached FAISS index search with metadata filters |
| `app/backend/services/rag_service.py` | `RAGService`, `_classify_groq_error`, `_invoke_with_bounded_retry` | Grounded RAG orchestration, `ChatGroq`, typed errors, genuine citations |
| `app/backend/api/routes.py` | 9 REST routes | `/health`, `/schemes`, `/eligibility/discover`, `/eligibility/check/{id}`, `/chat/ask`, etc. |
| `app/frontend/api_client.py` | `SchemeSaathiClient`, `BackendAPIError` | HTTP REST wrapper distinguishing connect vs. timeout vs. HTTP failures |
| `app/frontend/components/styles.py` & `layout.py` | `inject_theme_css`, `render_brand_and_theme_bar` | Light/Dark design tokens, responsive breakpoints, logo + theme toggle |
| `app/frontend/app_pages/find_schemes.py` & `ask_assistant.py` | Discovery cards, Follow-up form, FAQ grid | Complete interactive Discovery + Check Eligibility + FAQ/Groq chat UX |
