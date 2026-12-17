# SchemeSaathi — Complete B.Tech Project Study Guide

**Project:** SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant  
**Author:** Mehul Dangda (B.Tech IT Undergrad · SKIT Jaipur)  
**Repository:** https://github.com/mehuldangda/SchemeSaathi  
**Architecture:** Streamlit Frontend + FastAPI Backend + SQLite + Rule Engine + LangChain + Multilingual MiniLM + FAISS + Gemini API

---

## Table of Contents

1. Chapter 1 — Project Introduction  
2. Chapter 2 — Python Application Architecture (Frontend, Backend, REST APIs, Pydantic)  
3. Chapter 3 — Database Design & SQLite  
4. Chapter 4 — Deterministic Rule-Based Eligibility Engine  
5. Chapter 5 — Official Data Collection & Document Processing  
6. Chapter 6 — NLP & Multilingual Embeddings  
7. Chapter 7 — FAISS & Vector Search  
8. Chapter 8 — RAG Pipeline & Gemini Integration  
9. Chapter 9 — Testing & Retrieval Evaluation  
10. Chapter 10 — Deployment & Hosting Architecture  
11. Chapter 11 — Known Limitations & Future Improvements  
12. Chapter 12 — Complete Codebase Walkthrough & Request Tracing  

---

## Chapter 1 — Project Introduction

### 1.1 What is SchemeSaathi?
SchemeSaathi is a full-stack CivicTech web application designed to help citizens—especially college students, scholarship seekers, and families in Rajasthan and across India—discover relevant Central Government and Rajasthan State Government schemes, check whether they satisfy official eligibility rules, review required documents, and ask follow-up questions grounded in verified official government PDFs.

### 1.2 What Problem Does It Solve?
Discovering and understanding Indian government welfare schemes involves three practical obstacles:
1. **Scattered portals:** Scheme circulars live across separate portals (`scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`) wrapped in dense bureaucratic PDFs.
2. **Hard-to-read eligibility rules:** Thresholds like annual parental income ceilings (₹2.5 lakh vs. ₹4.5 lakh vs. ₹8.0 lakh), disability percentages (`>= 40%`), or merit percentile rules are buried across multi-page circulars.
3. **LLM hallucination risk:** Asking an ordinary AI chatbot "Am I eligible for X?" frequently yields confident-sounding guesses with wrong income thresholds or fabricated citations.

SchemeSaathi solves this by **splitting the problem cleanly into two independent systems**: a deterministic **Python Rule Engine** that checks eligibility thresholds transparently, and a **Retrieval-Augmented Generation (RAG) Assistant** that answers descriptive questions exclusively from indexed official PDFs with real page-number citations.

### 1.3 Who Are the Intended Users?
- College, polytechnic diploma, and postgraduate students checking NSP, AICTE, UGC, and Rajasthan HTE scholarships.
- SC, ST, OBC, EBC, DNT, PwD, and minority applicants (or children of Beedi/Cine/Mine workers and PM CARES children) identifying welfare and coaching schemes.
- Parents and career counselors comparing benefits and preparing document checklists before applying on official government portals.

### 1.4 Main Features Implemented
- **4-Tab Navigation:** `Home`, `Find Schemes` (with inline `Scheme Details & Document Checklist`), `Ask SchemeSaathi`, and `Compare Schemes`.
- **Progressive-Disclosure User Profile:** Collects 5 core fields (Age, State, Annual family income, Social category, Student status) and expands student/disability/special criteria conditionally—never asking for Aadhaar, bank account numbers, passwords, or certificate IDs.
- **Deterministic Eligibility Evaluation:** Evaluates **19 verified active schemes** (**16 Central**, **3 Rajasthan**) with explicit `PASS`, `FAIL`, and `UNKNOWN` condition breakdowns across 4 official outcomes.
- **Interactive Document Checklist & Scheme Details:** Separates `officially_required`, `conditional`, and `unconfirmed` documents.
- **Bilingual RAG Chat (`Ask SchemeSaathi`):** Answers English and Hindi questions grounded in **33 official PDFs** (**1,434 indexed chunks**) with exact `[Source N]` citations showing PDF filename, page number, excerpt, and official link.
- **Side-by-Side Comparison:** Compares 2 to 4 verified schemes across benefits, income limits, eligibility, required documents, and application steps.

### 1.5 Ready-to-Speak Introductions

**30-Second Explanation:**  
> "SchemeSaathi is my full-stack AI CivicTech project that helps students and citizens discover Central and Rajasthan government schemes without relying on guesswork. It pairs two separate systems behind a FastAPI and Streamlit architecture: a pure-Python deterministic rule engine that evaluates structured SQLite eligibility rules with PASS, FAIL, or UNKNOWN explanations, and a bilingual English-Hindi RAG pipeline using PyMuPDF, 384-dimensional multilingual embeddings, FAISS across 1,434 chunks from 33 official PDFs, and Gemini API to answer questions with verifiable page citations."

**2-Minute Walkthrough:**  
> "Usually when people ask a normal LLM chatbot about government scholarships, the model hallucinates old income limits or wrongly tells a student they qualify even when key information is missing. In SchemeSaathi, I separated eligibility calculation from text generation. Users enter basic non-sensitive profile details—age, state, annual income, social category, and whether they are a student—on a progressive-disclosure Streamlit frontend. Streamlit sends the payload via REST API to a FastAPI backend, where our Pydantic-validated rule engine checks 19 verified schemes in SQLite using nested ALL/ANY rules and nine explicit operators, ensuring missing inputs always become UNKNOWN rather than PASS. Alongside that, users can inspect document checklists, compare schemes side-by-side, or open Ask SchemeSaathi. There, a bilingual multilingual MiniLM model embeds the question into a 384-dimensional normalized vector, FAISS retrieves top-K page-preserved chunks from 33 audited official PDFs, and Gemini generates a cited plain-language answer—or falls back cleanly to showing raw excerpts if the API key is missing or rate-limited."

---

## Chapter 2 — Python Application Architecture

```
+---------------------------------------------------------------+
|  Streamlit Frontend (:8501) — app/frontend/                   |
|  4 Tabs: Home | Find Schemes | Ask SchemeSaathi | Compare     |
|  Session-only UserProfile in st.session_state (No PII saved)  |
+-------------------------------+-------------------------------+
                                |  HTTP REST JSON (httpx)
                                |  BACKEND_URL env / st.secrets
                                v
+---------------------------------------------------------------+
|  FastAPI Backend (:8000) — app/backend/main.py & routes.py    |
|  Pydantic v2 Schema Validation + CORS + Clean Error Handling  |
+---------------+-------------------------------+---------------+
                |                               |
                v                               v
+-------------------------------+   +---------------------------+
| Deterministic Rule Engine     |   | Bilingual RAG Pipeline    |
| eligibility_engine.py         |   | retrieval_service.py      |
| Zero LLM · PASS/FAIL/UNKNOWN  |   | SentenceTransformers +    |
| Reads SQLite (schemes.db)     |   | FAISS (1,434 chunks) +    |
|                               |   | LangChain + Gemini API    |
+-------------------------------+   +---------------------------+
```

### 2.1 Technology Deep Dive: Streamlit (Frontend)
1. **What it is:** An open-source Python framework that builds interactive web interfaces directly from Python scripts using reactive widgets.
2. **Why we used it:** Enables rapid development of multipage CivicTech forms, filters, chat UI (`st.chat_message`, `st.chat_input`), and custom HTML tables cleanly in pure Python.
3. **How it works:** On every widget interaction, Streamlit reruns the active page script top-to-bottom while preserving state inside `st.session_state`.
4. **Where it appears in our code:** `app/frontend/streamlit_app.py`, `app/frontend/app_pages/` (`home.py`, `find_schemes.py`, `ask_assistant.py`, `compare_schemes.py`), and `app/frontend/components/`.
5. **Why selected over alternatives:** React/Next.js would require maintaining a separate JavaScript build pipeline, Node runtime, and state library, which the project intentionally avoided so backend ML/RAG logic remains the core focus.
6. **Practical example:** When a user toggles *"Are you currently a student?"* from `No` to `Yes` in `app/frontend/components/profile_form.py`, Streamlit conditionally reveals the `Current education level / course` and `Last qualifying exam %` widgets immediately.
7. **Interview explanation:** *"We used Streamlit purely as a presentation layer that calls our FastAPI backend over HTTP via `httpx`. It keeps user profiles strictly in `st.session_state` with zero SQLite or Gemini imports on the frontend."*

### 2.2 Technology Deep Dive: FastAPI & REST APIs (Backend)
1. **What it is:** A modern, high-performance Python web framework using Python type hints to build REST APIs with automatic OpenAPI/Swagger documentation.
2. **Why we used it:** Cleanly decouples backend services (SQLite, FAISS, PyTorch embeddings, Gemini API) from the Streamlit UI, lets multiple clients (UI, Postman, `pytest` `TestClient`) test the same endpoints, and validates payloads automatically.
3. **How it works:** Incoming HTTP requests (`GET` to read data, `POST` to submit profiles/questions) hit route functions in `app/backend/api/routes.py`, undergo automatic Pydantic parsing, invoke backend service classes (`EligibilityEngine`, `RAGService`, `SchemeService`), and return serialized JSON.
4. **Where it appears in our code:** `app/backend/main.py` (lifespan seeding, CORS middleware) and `app/backend/api/routes.py` (7 endpoints: `/health`, `/schemes`, `/schemes/{scheme_id}`, `/eligibility/evaluate`, `/schemes/compare`, `/retrieval/search`, `/chat/ask`).
5. **Why selected over alternatives:** Compared to **Flask**, FastAPI offers built-in Pydantic validation, automatic `/docs` Swagger UI, async support, and cleaner `422 Unprocessable Entity` validation errors without boilerplate plugins. Compared to **Django**, FastAPI is far lighter when we do not need Django ORM or admin templates.
6. **Practical example:** Posting `{ "profile": { "age": 20, "annual_family_income": 220000 } }` to `POST /eligibility/evaluate` returns structured `PASS`/`FAIL`/`UNKNOWN` results across all 19 active schemes.
7. **Interview explanation:** *"FastAPI acts as the strict boundary between the Streamlit UI and our AI/rule engines. Every endpoint uses Pydantic models for input/output contracts, generates live Swagger docs at `/docs`, and works directly with our Postman collection and `TestClient` tests."*

### 2.3 Technology Deep Dive: Pydantic v2
1. **What it is:** A Python data validation and settings management library powered by type annotations (`BaseModel`, `BaseSettings`).
2. **Why we used it:** Prevents malformed inputs (negative income, age > 100, invalid comparison operators, too few schemes in `/schemes/compare`) from silently corrupting logic, and normalizes UI placeholders like `"Prefer not to say"`.
3. **How it works:** Before route handlers execute, Pydantic parses JSON bodies, coerces/validates field types and bounds (`ge=0`, `le=100`, `min_length=2`), runs custom `@field_validator` and `@model_validator` hooks, or raises structured validation errors.
4. **Where it appears in our code:** `app/backend/schemas/profile.py` (`UserProfile`), `app/backend/schemas/scheme.py` (`LeafRule`, `RuleGroup`, `SchemeDetail`), `app/backend/schemas/chat.py` (`ChatAskRequest`, `ChatAskResponse`), and `app/backend/config.py` (`Settings`).
5. **Why selected over alternatives:** Manual `if/else` dictionary checking is error-prone; standard `dataclasses` lack runtime type validation and JSON schema generation.
6. **Practical example:** In `app/backend/schemas/profile.py`, the `normalize_prefer_not_to_say` validator turns `"Prefer not to say"` or `"Not specified"` into `None`, and `sync_student_status` maps `is_student=True` automatically to `education_status="Enrolled / Studying"`.
7. **Interview explanation:** *"Pydantic enforces our data contracts at runtime. For instance, `UserProfile` automatically converts 'Prefer not to say' into `None` so our rule engine never treats missing information as eligible."*

---

## Chapter 3 — Database Design & SQLite

### 3.1 Technology Deep Dive: SQLite
1. **What it is:** A serverless, self-contained relational SQL database stored in a single `.db` file (`data/processed/schemesaathi.db`, size `136.0 KB`).
2. **Why we used it:** Stores structured scheme metadata, checklists, document provenance records, and machine-readable eligibility JSON trees with relational integrity and zero database server setup.
3. **How it works:** Python's built-in `sqlite3` module opens the file with `PRAGMA foreign_keys = ON;`. On startup (`app/backend/main.py`), `seed_database(reset=True)` validates `data/metadata/schemes_manifest.json` and populates the `schemes` and `source_documents` tables inside a transaction.
4. **Where it appears in our code:** `app/backend/database/db.py` (DDL schema & connection helper), `app/backend/database/seed.py` (manifest seeding), and `app/backend/services/scheme_service.py` (filtered queries).
5. **Why selected over alternatives:** Compared to **MySQL / PostgreSQL**, SQLite requires zero external daemon, zero credentials, and zero Docker DB overhead for 19 curated read-heavy schemes—while still teaching clean SQL schema design and foreign-key constraints. Compared to **MongoDB**, structured relational tables with `CHECK` constraints enforce strict `government_level` (`'Central'` or `'State'`) and `verification_status` invariants cleanly.
6. **Practical example:** Deleting or resetting a scheme row in `schemes` automatically cascades (`ON DELETE CASCADE`) to clean its child rows in `source_documents`.
7. **Interview explanation:** *"We use SQLite for structured source-of-truth scheme records and JSON eligibility rules, while FAISS holds vector embeddings for unstructured PDF text. SQLite gives us exact filtering and foreign-key provenance in a portable 136 KB file without database server overhead."*

### 3.2 Relational Schema Overview

| Table | Primary Key | Key Columns | Purpose |
|---|---|---|---|
| `schemes` | `scheme_id` (`TEXT`) | `scheme_name`, `scheme_category`, `government_level`, `state`, `responsible_department`, `verification_status`, `eligibility_rules_json`, `documents_checklist_json` | Core metadata, structured checklist JSON, nested rule tree JSON |
| `source_documents` | `document_id` (`TEXT`) | `scheme_id` (`FK -> schemes`), `source_document_name`, `source_type`, `official_source_url`, `local_file_path`, `date_last_verified` | Official PDF provenance per scheme (`ON DELETE CASCADE`) |

---

## Chapter 4 — Deterministic Rule-Based Eligibility Engine

### 4.1 Why Deterministic Logic Beats LLMs for Eligibility
Eligibility decisions are binary/logical evaluations against legal cutoffs (`income <= 450000`, `disability_percentage >= 40`, `age between [18, 35]`). LLMs are next-token predictors—if prompted directly with user age/income, they can hallucinate pass verdicts, drift across paraphrases, or accidentally satisfy omitted criteria. Therefore, `app/backend/services/eligibility_engine.py` has **zero imports** from LangChain or Gemini.

### 4.2 Rule Tree Structure (`LeafRule` & `RuleGroup`)
- **`LeafRule`:** Checks one `UserProfile` attribute (`field`, `operator`, `value`, `mandatory`, `verified`, `source_reference`).
- **`RuleGroup`:** Combines nested `LeafRule` or `RuleGroup` children with `logic = "ALL"` (AND) or `logic = "ANY"` (OR).

### 4.3 All 9 Implemented Comparison Operators (Zero `eval()`)

| Operator | Meaning | Example Criterion |
|---|---|---|
| `equals` | Case-insensitive string / exact value equality | `gender == "Female"` (AICTE Pragati) |
| `not_equals` | Not equal to target | `state != ...` |
| `in` | Value belongs to target list | `social_category in ["SC"]` |
| `not_in` | Value excluded from list | `education_status not_in [...]` |
| `greater_than` | Strictly greater than numeric threshold | `age > ...` |
| `greater_than_or_equal` | Greater than or equal to numeric threshold | `disability_percentage >= 40` (DEPwD / Saksham) |
| `less_than` | Strictly less than numeric threshold | `age < 30` (Free Coaching) |
| `less_than_or_equal` | Less than or equal to threshold (inclusive) | `annual_family_income <= 450000` (CSSS) |
| `between` | Inclusive `[low, high]` numeric range | `age between [18, 35]` |

### 4.4 Condition Truth Table (`PASS` / `FAIL` / `UNKNOWN`)
1. `verified == False` -> **`UNKNOWN`** (unverified guidelines never fake PASS/FAIL).
2. `user_val is None` -> **`UNKNOWN`** (missing profile fields never silently pass).
3. `RuleGroup(ALL)`: any `FAIL` -> `FAIL`; else any `UNKNOWN` -> `UNKNOWN`; else `PASS`.
4. `RuleGroup(ANY)`: any `PASS` -> `PASS`; else any `UNKNOWN` -> `UNKNOWN`; else `FAIL`.

### 4.5 Four Official Scheme-Level Outcomes
1. **`Eligible based on available criteria`:** Verified scheme, 0 mandatory `FAIL`s, 0 mandatory `UNKNOWN`s.
2. **`Potentially eligible / More information needed`:** 0 mandatory `FAIL`s, >= 1 mandatory `UNKNOWN` (and either >= 1 `PASS` or `partially_verified`).
3. **`Not eligible based on stated criteria`:** >= 1 verified mandatory rule evaluates to `FAIL`.
4. **`Unable to determine`:** Scheme marked `unverified`, empty rules, or 0 evaluated conditions (`passed_count == 0` and `failed_count == 0`).

### 4.6 Real Scheme Example: `central-free-coaching-sc-obc-pmcares`
This scheme uses a nested `RuleGroup(logic="ANY")` combining two branches:
- **Branch A (`ALL`):** `social_category in ["SC", "OBC"]` AND `annual_family_income <= 800000`
- **Branch B (`LeafRule`):** `is_pm_cares_child == True` (no income/caste ceiling for PM CARES Children)  
Combined with an outer `LeafRule`: `age < 30` (Guidelines p.2–3).

---

## Chapter 5 — Official Data Collection & Document Processing

### 5.1 Official Portal Sourcing & Audit Policy
All active documents come strictly from official domains (`scholarships.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`). During our data audit:
- **Retained Active Corpus:** **19 verified schemes** (**16 Central**, **3 Rajasthan**) backed by **33 text-extractable PDFs** (~39.5 MB in `data/raw_documents/`).
- **Excluded & Archived (`data/metadata/excluded_schemes_audit.json`):** 3 Rajasthan SJE schemes (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 FAQ PDF (`central_nmmss_faq.pdf`) were moved to `data/archived_documents/` because their official circulars are **image-only scanned PDFs** (0 extractable text via PyMuPDF) or navigation-only ASP.NET links. Rather than introducing fragile OCR or scraping third-party blogs, SchemeSaathi excludes them transparently.
- **BeautifulSoup Removal Decision:** Because 100% of verified active scheme documentation is available as official PDFs (providing exact page citations and version dates), HTML scraping (`html_extractor.py`, `beautifulsoup4`, `lxml`) was audited and cleanly removed.

### 5.2 Technology Deep Dive: PyMuPDF (`import pymupdf`)
1. **What it is:** High-speed Python bindings for MuPDF used to inspect PDF metadata and extract page text.
2. **Why we used it:** Extracts embedded text **page-by-page**, preserves page indices for citations, handles Indian official PDF layouts cleanly, and detects image-only scanned PDFs without crashing.
3. **How it works:** `extract_pdf_pages()` iterates `0 .. total_pages - 1`, reads `page.get_text("text")`, passes it through `clean_extracted_text()`, flags pages with `< 20` characters in `empty_or_scanned_pages`, and creates `ExtractedSegment(text, page_number=page_index + 1, section=heading)`.
4. **Where it appears in our code:** `app/ingestion/extractors/pdf_extractor.py`.
5. **Why selected over alternatives:** Significantly faster and cleaner at multi-column text extraction than legacy `PyPDF2`/`pypdf`, while requiring zero heavy Java runtime (unlike `pdfbox`/`tika`).
6. **Practical example:** Extracting `central_csss_guidelines.pdf` yields individual `ExtractedSegment` records tagged `page_number=1`, `2`, `3`, etc., enabling citations like `(CSSS Guidelines Updated, Page 3)`.
7. **Interview explanation:** *"PyMuPDF extracts official circulars page-by-page so we never lose page numbers, and it immediately flags 0-character scanned PDFs during auditing so image scans aren't silently indexed as empty data."*

### 5.3 Text Cleaning & Page-Preserving Chunking
- **`clean_extracted_text()` (`app/ingestion/cleaner.py`):** Runs `unicodedata.normalize("NFKC", text)`, rejoins hyphenated line wraps, preserves Hindi Devanagari characters (`\u0900-\u097F`) and `₹`, and collapses redundant whitespace.
- **`chunk_segments()` (`app/ingestion/chunking.py`):** Uses LangChain's `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`, separators `["\n\n", "\n", ". ", "। ", " ", ""]`). Crucially, splitting runs **inside each page segment separately** so Page 2 text never merges with Page 3 text in the same chunk.
- **Why Overlap (150 chars)?** Prevents splitting a sentence or income limit across chunk boundaries without context loss (~18.75% overlap balances recall vs. vector bloat across **1,434 chunks**).

---

## Chapter 6 — NLP & Multilingual Embeddings

### 6.1 Technology Deep Dive: Sentence Transformers
1. **What it is:** A Python framework built over HuggingFace Transformers and PyTorch that turns sentences/paragraphs into dense fixed-length numeric vectors (`embeddings`) capturing semantic meaning.
2. **Why we used it:** Keyword search fails when a student searches *"financial help for blind engineering students"* while the circular uses *"Post-Matric Scholarship for Students with Disabilities"* or asks in Hindi (*"असंगठित कामगार बच्चों के लिए छात्रवृत्ति"*). Semantic embeddings match meaning across synonyms and languages.
3. **How it works:** `EmbeddingModel` (`app/ingestion/embeddings.py`) loads **`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`**, which projects text into a **384-dimensional** floating-point space across 50+ languages including English and Hindi. Vectors are L2-normalized (`normalize_embeddings=True`) to unit length (`||v|| = 1`).
4. **Where it appears in our code:** `app/ingestion/embeddings.py`, `app/ingestion/build_vector_index.py`, and `app/backend/services/retrieval_service.py`.
5. **Why selected over alternatives:** Unlike English-only models (`all-MiniLM-L6-v2`), `paraphrase-multilingual-MiniLM-L12-v2` aligns English PDF passages and Hindi user queries in the same shared 384-d vector space while staying compact (~470 MB vs. multi-GB `bge-m3` or API-paid `text-embedding-3`).
6. **Practical example:** Our Hindi query in `tests/eval_dataset.json` (`eval_08`: *"बीड़ी श्रमिकों के बच्चों के लिए पोस्ट मैट्रिक छात्रवृत्ति की आय सीमा क्या है?"*) retrieves relevant English PDF chunks because Hindi and English meanings map nearby in the 384-d embedding space.
7. **Interview explanation:** *"We use `paraphrase-multilingual-MiniLM-L12-v2` to map both English official PDFs and English/Hindi user questions into L2-normalized 384-dimensional vectors so semantic similarity works cross-lingually offline without per-token embedding API costs."*

---

## Chapter 7 — FAISS & Vector Search

### 7.1 Technology Deep Dive: FAISS (`IndexFlatIP`)
1. **What it is:** Facebook AI Similarity Search (FAISS) is a C++/Python library optimized for fast similarity lookup across dense numeric vectors.
2. **Why we used it:** Quickly ranks all **1,434 official document chunks** against any incoming query vector in milliseconds without running an external vector database server.
3. **How it works:** Because `EmbeddingModel` outputs L2-normalized unit vectors (`||u|| = ||v|| = 1`), the **Inner Product** (`u · v`) equals exact **Cosine Similarity** (`cos(θ)` in `[-1, 1]`). `faiss.IndexFlatIP(384)` stores a `(1434, 384)` float32 matrix and returns exact Top-K scores and row indices.
4. **Where it appears in our code:** `app/ingestion/build_vector_index.py` creates `data/vector_store/index.faiss` and `chunks_metadata.json`; `app/backend/services/retrieval_service.py` executes `index.search(query_vector, candidate_k)`.
5. **Why selected over alternatives:** For 1,434 chunks (~2.2 MB raw index), exact `IndexFlatIP` delivers 100% recall in < 2 ms without approximate-index (`IVF`/`HNSW`) training inaccuracies or running separate cloud DBs (Pinecone/Qdrant/Chroma server).
6. **Metadata Filtering Pattern:** FAISS itself only stores vectors + integer IDs (`0..1433`). When `scheme_id` or `government_level` filtering is enabled, `RetrievalService` over-fetches `candidate_k = min(max(top_k * 10, 50), total_vectors)` from FAISS, looks up each row ID in `chunks_metadata.json`, drops non-matching schemes or chunks below `min_score=0.15`, and returns up to `top_k` results.
7. **SQLite vs. FAISS:** SQLite answers *exact structured queries* ("Return rules for `central-pm-usp-csss`"); FAISS answers *unstructured semantic queries* ("Which PDF paragraphs explain hostel fee reimbursement?"). Both are essential.

---

## Chapter 8 — RAG Pipeline & Gemini Integration

### 8.1 Retrieval-Augmented Generation Flow
1. User submits a question on `Ask SchemeSaathi` (`POST /chat/ask`).
2. `RAGService.ask()` applies referential query expansion if a specific scheme is selected (e.g., `"what is this scheme for"` adds the scheme name from `SCHEME_REFERENTIAL_HINTS`).
3. `RetrievalService.search()` encodes the query and fetches up to `top_k` (default `5`) chunks from FAISS.
4. **Evidence Guardrail:** If no chunks exist or the highest score is `< MIN_EVIDENCE_SCORE (0.25)`, `RAGService` returns `llm_status="insufficient_evidence"` immediately without calling Gemini.
5. **Prompt & Context Construction:** `LangChain` (`ChatPromptTemplate` in `app/prompts/rag_prompts.py`) wraps retrieved chunks inside `<RETRIEVED_CONTEXT>` tags, explicitly instructing Gemini to treat document text as untrusted data (defending against indirect prompt injection), answer only from retrieved text, match English/Hindi language, and reference `[Source N]` labels.
6. **Generation & Citation Synthesis:** `RAGService` invokes `prompt | ChatGoogleGenerativeAI | StrOutputParser()` (`GEMINI_MODEL` env var, default `gemini-3.5-flash-lite`) and builds `Citation` objects deterministically in Python from chunk metadata—so URLs and page numbers can **never** be hallucinated by the LLM.
7. **Failure Safety:** Missing `GEMINI_API_KEY` returns `llm_status="gemini_not_configured"`; API quota (`429`) or network errors return `llm_status="gemini_quota_or_api_error"`, both showing genuine retrieved official excerpts instead of failing silently or faking AI answers.

### 8.2 LangChain's Role
SchemeSaathi intentionally uses LangChain **only** where it simplifies real engineering (`RecursiveCharacterTextSplitter`, `ChatPromptTemplate`, `ChatGoogleGenerativeAI`, and LCEL `prompt | llm | StrOutputParser()`), avoiding heavy agent abstractions like LangGraph.

---

## Chapter 9 — Testing & Retrieval Evaluation

### 9.1 Automated Test Suite (`pytest`)
All tests live under `tests/` and run with zero Gemini API quota consumption via unittest mocking and FastAPI `TestClient`:

| Test File | What It Verifies |
|---|---|
| `tests/test_eligibility.py` | 10 tests: all-pass, single fail, income boundaries (`449,999` / `450,000` / `450,001`), missing `None` -> `UNKNOWN`, `"Prefer not to say"`, nested `ALL`/`ANY` + `between`, unverified rules, student sync, worker-ward rules |
| `tests/test_ingestion.py` | 4 tests: Hindi/₹ cleaning, PyMuPDF 1-based page numbers, chunk metadata retention, empty/scanned PDF detection |
| `tests/test_retrieval.py` | 5 tests: FAISS build/save/load + filtering, unrelated query refusal, missing key & mocked LLM/quota fallback, production index integrity (`19` schemes, `1,434` chunks), scheme-filtered generic query hints |
| `tests/test_schemes.py` | 2 tests: Pydantic manifest validation (verifying exclusions aren't active) + SQLite seed/filter checks |
| `tests/test_api.py` | 1 comprehensive integration test covering all 7 REST endpoints (`/health`, `/schemes`, `/schemes/{id}`, `/eligibility/evaluate`, `/schemes/compare`, `/retrieval/search`, `/chat/ask`) |
| `tests/test_frontend.py` | 1 headless `AppTest` smoke test verifying all 4 UI pages (`Home`, `Find Schemes`, `Ask SchemeSaathi`, `Compare Schemes`) render with mocked REST client |

*(22 tests across 6 test modules — verified passing `22 passed in 13.03s`.)*

### 9.2 Quantitative Retrieval Benchmark (`scripts/evaluate_retrieval.py`)
Evaluated on `tests/eval_dataset.json` (**10 representative queries**: 9 English + 1 Hindi, `top_k=5`):
- **Hit@5 (`hit_rate`):** **10/10 (`1.0`)** — meaning at least one relevant official scheme chunk appeared in the Top-5 FAISS results for all 10 test queries.
- **Mean Reciprocal Rank (`mrr`):** **`0.85`** — meaning the first relevant chunk ranked at `#1` for 8 queries and `#4` for 2 queries (`8*1.0 + 2*0.25 = 8.5 / 10 = 0.85`).
- **Critical Distinction:** Hit@5 measures **retrieval effectiveness on a 10-query test set**, NOT end-to-end LLM response accuracy across all real-world phrasing.

---

## Chapter 10 — Deployment & Hosting Architecture

### 10.1 Verified Local Footprint
- Official raw PDFs (`33` files): **`40,400.6 KB`** (~39.5 MB)
- FAISS vector store + metadata (`3` files): **`3,987.2 KB`** (~3.9 MB)
- SQLite DB (`schemesaathi.db`): **`136.0 KB`**
- PyTorch + `paraphrase-multilingual-MiniLM-L12-v2`: **~700–900 MB RSS** inside FastAPI process

### 10.2 Supported Hosting Topologies
1. **Local Windows / Linux:** Two terminals (`uvicorn app.backend.main:app` on `:8000` + `streamlit run app/frontend/streamlit_app.py` on `:8501`), with `.env` holding `GEMINI_API_KEY`.
2. **Docker / Docker Compose (`Dockerfile`, `docker-compose.yml`):** Separates `backend` (`:8000`, healthchecked) and `frontend` (`:8501`, `BACKEND_URL=http://backend:8000`) or runs single-container mode via `scripts/docker_entrypoint.sh`. `.dockerignore` keeps `.env` and `.venv` out of images.
3. **Render (`render.yaml`):** Docker deployment configured with `healthCheckPath: /_stcore/health` and dynamic `$PORT`. Requires `Starter` (2 GB+ RAM) rather than Render's 512 MB Free tier because PyTorch + MiniLM exceeds 512 MB RSS.
4. **Split Free-Tier Cloud Deployment:** Host FastAPI on **Hugging Face Spaces (CPU Basic — 16 GB RAM)** with `GEMINI_API_KEY` secret, and host the lightweight REST-only Streamlit frontend on **Streamlit Community Cloud** with `BACKEND_URL` configured in Streamlit Secrets (`.streamlit/secrets.toml`).

---

## Chapter 11 — Known Limitations & Future Improvements

### 11.1 Current Limitations
1. **Image-Only Scanned Circulars:** 3 Rajasthan SJE schemes (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 NMMSS FAQ were excluded from active evaluation because PyMuPDF extracts 0 characters without OCR.
2. **Dense-Only Retrieval:** FAISS `IndexFlatIP` matches semantic meaning well, but exact government circular memo IDs or numeric codes could benefit from lexical keyword scoring.
3. **Static Periodic Verification:** Scheme deadlines and income caps must be periodically re-verified against official circulars (tracked by `date_last_verified`).
4. **10-Query Evaluation Scope:** Our retrieval benchmark provides useful baseline regression signal (`Hit@5 = 10/10`, `MRR = 0.85`), not exhaustive coverage of every possible citizen query.
5. **Memory Overhead for Embeddings:** Local PyTorch inference requires ~700–900 MB RAM, ruling out ultra-small 512 MB free PaaS containers.

### 11.2 Future Improvements
- Add hybrid **BM25 + FAISS (Reciprocal Rank Fusion)** retrieval for exact circular IDs.
- Integrate carefully audited **OCR** (e.g., PaddleOCR / Tesseract + human review) only if official Rajasthan portals continue publishing un-OCRed scans.
- Expand verified state coverage beyond Rajasthan and add automated circular-change monitoring alerts.
- Expand benchmark evaluation to 50+ queries including faithfulness/groundedness LLM-as-a-judge checks.

---

## Chapter 12 — Complete Codebase Walkthrough & Request Tracing

### 12.1 Key Project Directory Map

| Path | Responsibility |
|---|---|
| `app/backend/config.py` | Environment settings (`GEMINI_API_KEY`, `GEMINI_MODEL`, `BACKEND_URL`, `PORT`, `CORS_ALLOWED_ORIGINS`) |
| `app/backend/main.py` | FastAPI initialization, CORS setup, startup SQLite seeding (`reset=True`), route mounting |
| `app/backend/api/routes.py` | 7 REST API endpoints + HTTP error mapping |
| `app/backend/database/db.py` & `seed.py` | SQLite DDL schema (`schemes`, `source_documents`) & seeding from manifest |
| `app/backend/schemas/` | `profile.py`, `scheme.py`, `chat.py` Pydantic v2 models |
| `app/backend/services/eligibility_engine.py` | Pure-Python deterministic evaluator (`evaluate_scheme`, `evaluate_all_schemes`) |
| `app/backend/services/retrieval_service.py` | Cached FAISS + `chunks_metadata.json` loader & metadata-filtered search |
| `app/backend/services/rag_service.py` | Evidence thresholding, LangChain prompt invocation, deterministic `Citation` builder |
| `app/ingestion/build_manifest.py` | Authoritative 19-scheme registry builder writing `data/metadata/schemes_manifest.json` |
| `app/ingestion/extractors/pdf_extractor.py` | PyMuPDF page-preserving extraction & empty-page diagnostics |
| `app/ingestion/chunking.py` & `embeddings.py` | LangChain page-isolated chunking (`800/150`) & 384-d MiniLM encoding |
| `app/ingestion/build_vector_index.py` | Persists `index.faiss`, `chunks_metadata.json`, `index_manifest.json` |
| `app/frontend/streamlit_app.py` | Theme injection, 4-tab `st.navigation` router |
| `app/frontend/api_client.py` | `SchemeSaathiClient` wrapping all backend calls via `httpx` |
| `app/frontend/app_pages/` | `home.py`, `find_schemes.py`, `ask_assistant.py`, `compare_schemes.py` |
| `app/frontend/components/` | `styles.py`, `layout.py`, `profile_form.py`, `scheme_cards.py` |

### 12.2 Trace 1: How Eligibility Evaluation Travels End-to-End
1. User enters Age, State, Income, Category, and Student status in `app/frontend/components/profile_form.py`.
2. `find_schemes.py` calls `client.evaluate_eligibility(profile=profile_payload)` (`api_client.py`), sending `POST /eligibility/evaluate`.
3. `routes.py` validates `profile_payload` against `UserProfile` (`sync_student_status` maps `is_student=True` -> `education_status="Enrolled / Studying"`, `"Prefer not to say"` -> `None`).
4. `SchemeService.get_all_scheme_details()` reads all **19 schemes** and parses `eligibility_rules_json` from SQLite.
5. `evaluate_all_schemes()` evaluates each `LeafRule` and nested `RuleGroup` recursively, producing `PASS`/`FAIL`/`UNKNOWN`, counts, and one of the 4 official outcomes, sorted cleanly (`Eligible` -> `Potentially eligible` -> `Unable to determine` -> `Not eligible`).
6. FastAPI returns JSON; `render_eligibility_result_card()` displays color-coded pills and wrapped HTML breakdown tables without arbitrary scores.

### 12.3 Trace 2: How a RAG Query Travels from Input to Cited Answer
1. User types `"What is the income limit and scholarship rate under PM-USP CSSS?"` in `ask_assistant.py`.
2. Frontend calls `client.ask_question(...)` -> `POST /chat/ask` (`ChatAskRequest`).
3. `RAGService.ask()` calls `RetrievalService.search()` -> `EmbeddingModel.embed_query()` creates a normalized `(1, 384)` vector -> `faiss.IndexFlatIP.search()` finds matching chunk indices -> `chunks_metadata.json` supplies text + provenance.
4. `RAGService` verifies `top_score >= 0.25`, builds `<RETRIEVED_CONTEXT>` tagged `[Source 1] ... [Source 5]`, and runs `build_rag_prompt() | ChatGoogleGenerativeAI | StrOutputParser()`.
5. `_build_citations()` constructs verified `Citation` objects from chunk metadata (`source_document`, `page_number`, `official_source_url`, `excerpt`), and Streamlit displays the grounded reply inside `st.chat_message` with an expandable `Official sources & citations` panel.
