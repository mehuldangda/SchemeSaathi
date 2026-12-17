# SchemeSaathi

**AI-Powered Government Scheme Discovery & Eligibility Assistant (Central Government & Rajasthan)**

SchemeSaathi helps students and citizens discover relevant Central Government and Rajasthan State schemes, evaluate their profile deterministically against official rules, inspect required document checklists, compare schemes side-by-side, and ask English or Hindi questions grounded exclusively in official government PDFs with verifiable page citations.

> **Disclaimer:** SchemeSaathi is an independent educational project, not an official government portal. Eligibility results are preliminary and informational. Always verify final requirements, benefits, deadlines, and approvals with the responsible government department.

---

## Table of Contents

- [Project Overview & Problem Statement](#project-overview--problem-statement)
- [Key Features](#key-features)
- [Screenshots](#screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Folder Structure](#folder-structure)
- [Official Data Sources & Verification Audit](#official-data-sources--verification-audit)
- [How the Eligibility Engine Works](#how-the-eligibility-engine-works)
- [RAG Pipeline Explanation](#rag-pipeline-explanation)
- [REST API Endpoints](#rest-api-endpoints)
- [Local Setup & Running the Application](#local-setup--running-the-application)
- [Automated Testing & Retrieval Benchmark](#automated-testing--retrieval-benchmark)
- [Deployment Options](#deployment-options)
- [Privacy & Security Measures](#privacy--security-measures)
- [Limitations & Future Improvements](#limitations--future-improvements)
- [Documentation & Interview Study Material](#documentation--interview-study-material)
- [Author & Contact](#author--contact)

---

## Project Overview & Problem Statement

Navigating Indian government scholarships and welfare benefits is difficult because rules live across fragmented portals in dense multi-page circulars. Meanwhile, asking a generic AI chatbot *"Am I eligible for this scholarship?"* frequently produces confident guesses with outdated income thresholds, fabricated portal URLs, or wrong eligibility verdicts when user details are missing.

SchemeSaathi separates **eligibility evaluation** from **generative explanation**:
1. **Deterministic Rule Engine (Zero LLM):** Evaluates non-sensitive user profile inputs against verified machine-readable rule trees (`PASS` / `FAIL` / `UNKNOWN`) stored in SQLite.
2. **Evidence-Grounded RAG Assistant:** Searches **1,434 page-preserved chunks** across **33 verified official PDFs** in FAISS and generates explanations strictly from retrieved context via the Gemini API, complete with exact PDF file names and page numbers.

---

## Key Features

- **4-Tab Guided Interface (`Home`, `Find Schemes`, `Ask SchemeSaathi`, `Compare Schemes`):** Streamlined navigation with inline scheme details and responsive desktop/mobile layout.
- **Progressive-Disclosure User Profile:** Starts with 5 core inputs (*Age, State of residence, Annual family income, Social category, Student Yes/No*), revealing education, percentage, disability, or special criteria conditionally—with *Prefer not to say* options and Edit/Reset controls.
- **Deterministic Eligibility Matching:** Evaluates **19 verified active schemes** (**16 Central**, **3 Rajasthan**) using 9 safe comparison operators and nested `ALL`/`ANY` logic, outputting transparent `PASS`, `FAIL`, and `UNKNOWN` condition tables.
- **Inline Scheme Details & Interactive Document Checklist:** Distinguishes *Officially required*, *Conditional*, and *Not confirmed* documents alongside verified steps and official portal/PDF links.
- **Bilingual Grounded Q&A (`Ask SchemeSaathi`):** Supports English and Hindi queries using multilingual embeddings and Gemini, citing exact PDF pages (`[Source N]`) and degrading gracefully to retrieved excerpts when no API key or quota is available.
- **Side-by-Side Comparison:** Compares 2 to 4 schemes across department, benefits, income rules, documents, and application steps.

---

## Screenshots

| Home Landing (Desktop) | Mobile Responsive View (`390px`) |
|---|---|
| ![Home Landing](docs/screenshots/01_home_landing.png) | ![Mobile Responsive](docs/screenshots/06_mobile_responsive.png) |

| Find Schemes & Rule Breakdown | Scheme Details & Document Checklist |
|---|---|
| ![Find Schemes Results](docs/screenshots/02_find_schemes_results.png) | ![Scheme Details and Checklist](docs/screenshots/03_scheme_details_checklist.png) |

| Ask SchemeSaathi (Grounded RAG Reply) | Side-by-Side Scheme Comparison |
|---|---|
| ![Ask SchemeSaathi RAG](docs/screenshots/04_ask_schemesaathi_rag.png) | ![Compare Schemes](docs/screenshots/05_compare_schemes.png) |

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Language** | Python 3.11 |
| **Frontend** | Streamlit, Pandas (display utilities), HTTPX |
| **Backend & Validation** | FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`) |
| **RAG & AI** | LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-google-genai`), Gemini API, Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d), FAISS (`faiss-cpu`) |
| **Database & Extraction** | SQLite (`sqlite3`), PyMuPDF (`pymupdf`) |
| **Testing & Containers** | Pytest, FastAPI `TestClient` (HTTPX), Docker, Docker Compose, Render Blueprint |

---

## System Architecture

```mermaid
flowchart TB
    U["User Browser (Desktop / Mobile)"] --> FE["Streamlit Frontend (:8501)<br/>Home · Find Schemes · Ask SchemeSaathi · Compare Schemes<br/>Session-only UserProfile (st.session_state)"]
    FE -->|"HTTP REST JSON (api_client.py · BACKEND_URL)"| API["FastAPI Backend (:8000)<br/>Pydantic v2 Schemas + CORS"]
    API --> EE["Rule-Based Eligibility Engine<br/>(eligibility_engine.py · Zero LLM)"]
    API --> RAG["RAG Pipeline Service<br/>(rag_service.py + LangChain)"]
    API --> SS["Scheme Service<br/>(scheme_service.py)"]
    EE --> DB[("SQLite<br/>data/processed/schemesaathi.db<br/>19 Schemes · 33 Source Docs")]
    SS --> DB
    RAG --> RET["Retrieval Service<br/>(retrieval_service.py)"]
    RET --> ST["Sentence Transformers<br/>paraphrase-multilingual-MiniLM-L12-v2 (384-d)"]
    RET --> FAISS[("FAISS IndexFlatIP + Metadata JSON<br/>1,434 Chunks · Page-Preserved")]
    RAG -->|"Only when GEMINI_API_KEY set & score >= 0.25"| GEM["Gemini API<br/>(GEMINI_MODEL env var)"]
```

Streamlit communicates strictly over HTTP with FastAPI (`app/frontend/api_client.py`), never touching SQLite, FAISS, or the Gemini API key directly.

---

## Folder Structure

```text
SchemeSaathi/
├── app/
│   ├── backend/
│   │   ├── api/routes.py                 # 7 REST endpoints
│   │   ├── database/{db.py,seed.py}      # SQLite DDL & manifest seeding
│   │   ├── schemas/{profile,scheme,chat}.py
│   │   ├── services/
│   │   │   ├── eligibility_engine.py     # Deterministic ALL/ANY engine
│   │   │   ├── rag_service.py            # Evidence gating, LangChain + Gemini, citations
│   │   │   ├── retrieval_service.py      # Metadata-filtered FAISS similarity search
│   │   │   └── scheme_service.py         # SQLite scheme queries
│   │   ├── config.py                     # Env settings (PORT, BACKEND_URL, CORS, GEMINI_*)
│   │   └── main.py                       # FastAPI lifespan & CORS middleware
│   ├── frontend/
│   │   ├── app_pages/{home,find_schemes,ask_assistant,compare_schemes}.py
│   │   ├── components/{layout,profile_form,scheme_cards,styles}.py
│   │   ├── api_client.py                 # REST HTTP client via httpx
│   │   ├── site_config.py                # Author branding & footer links
│   │   └── streamlit_app.py              # 4-tab navigation & theme setup
│   ├── ingestion/
│   │   ├── extractors/pdf_extractor.py   # PyMuPDF page-preserving extraction + scan detection
│   │   ├── build_manifest.py             # 19-scheme registry builder
│   │   ├── build_vector_index.py         # Generates FAISS index & chunks_metadata.json
│   │   ├── chunking.py                   # LangChain page-isolated chunking (800/150)
│   │   ├── cleaner.py                    # NFKC + Hindi/Devanagari + ₹ preservation
│   │   ├── download_official_docs.py     # Official portal PDF fetcher
│   │   └── embeddings.py                 # Multilingual MiniLM (384-d, L2-normalized)
│   └── prompts/rag_prompts.py            # Grounded, injection-resistant prompt template
├── data/
│   ├── raw_documents/                    # 33 verified official PDFs (~39.5 MB)
│   ├── archived_documents/               # 8 excluded scanned PDFs & SJE nav HTMLs
│   ├── metadata/{schemes_manifest.json,excluded_schemes_audit.json}
│   ├── processed/schemesaathi.db         # Seeded SQLite DB (136 KB)
│   └── vector_store/                     # index.faiss, chunks_metadata.json, index_manifest.json (~3.9 MB)
├── docs/                                 # Technical docs, Word guides, screenshots, Postman collection
├── scripts/{docker_entrypoint.sh,evaluate_retrieval.py,run_local.ps1}
├── tests/                                # 22 Pytest tests + 10-query retrieval benchmark
├── .streamlit/{config.toml,secrets.toml.example}
├── .env.example
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── render.yaml
└── requirements.txt
```

---

## Official Data Sources & Verification Audit

Primary sources come exclusively from official portals:
- **National Scholarship Portal (`scholarships.gov.in`)**
- **Government of India myScheme (`myscheme.gov.in`)**
- **Rajasthan Higher & Technical Education (`hte.rajasthan.gov.in`)**
- **Rajasthan Social Justice & Empowerment (`sje.rajasthan.gov.in`)**

During final corpus curation ([docs/DATA_SOURCES_AND_PIPELINE.md](docs/DATA_SOURCES_AND_PIPELINE.md)):
- **19 verified active schemes** (**16 Central**, **3 Rajasthan**) are backed by **33 text-extractable official PDFs**.
- **3 Rajasthan schemes** (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 FAQ PDF (`central_nmmss_faq.pdf`) relied on **image-only scanned PDFs** (0 extractable text via PyMuPDF without OCR) or navigation-only HTML links; they were archived in `data/archived_documents/` and logged in [data/metadata/excluded_schemes_audit.json](data/metadata/excluded_schemes_audit.json).
- Because 100% of verified active scheme text comes cleanly from official PDFs with page numbers, HTML extraction (`beautifulsoup4`, `lxml`, `html_extractor.py`) was cleanly removed.

---

## How the Eligibility Engine Works

`app/backend/services/eligibility_engine.py` evaluates `UserProfile` deterministically with **zero LLM calls** ([docs/ELIGIBILITY_ENGINE.md](docs/ELIGIBILITY_ENGINE.md)):
- **Rule Nodes:** `LeafRule` + recursive `RuleGroup` (`ALL` / `ANY`), without `eval()`.
- **9 Operators:** `equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`.
- **Transparent Missing-Data Handling:** Any left-blank field, `"Prefer not to say"`, or unverified rule returns **`UNKNOWN`**, never silently `PASS`.
- **Four Outcomes:**
  1. `Eligible based on available criteria`
  2. `Potentially eligible / More information needed`
  3. `Not eligible based on stated criteria`
  4. `Unable to determine`

---

## RAG Pipeline Explanation

1. **Extract (`pdf_extractor.py`):** PyMuPDF reads PDFs page-by-page (`page_number` 1-based) and detects empty/scanned pages.
2. **Clean & Chunk (`cleaner.py`, `chunking.py`):** NFKC normalization keeping Devanagari & `₹`; `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) runs per page so page numbers never cross chunks -> **1,434 chunks**.
3. **Embed & Index (`embeddings.py`, `build_vector_index.py`):** `paraphrase-multilingual-MiniLM-L12-v2` outputs L2-normalized **384-d vectors** saved in `faiss.IndexFlatIP` alongside `chunks_metadata.json`.
4. **Retrieve & Generate (`retrieval_service.py`, `rag_service.py`):** Filters by `scheme_id` / `government_level`, gates calls on `MIN_EVIDENCE_SCORE=0.25`, wraps passages inside `<RETRIEVED_CONTEXT>` against prompt injection, calls Gemini (`GEMINI_MODEL`), and builds citations strictly from chunk metadata ([docs/RAG_EXPLAINED.md](docs/RAG_EXPLAINED.md)).

---

## REST API Endpoints

Postman collection available at [docs/SchemeSaathi.postman_collection.json](docs/SchemeSaathi.postman_collection.json); full schemas in [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

- `GET /health` — Backend readiness, active scheme count (`19`), chunk count (`1434`), Gemini config status
- `GET /schemes` — List/filter active schemes (`government_level`, `state`, `category`, `search`)
- `GET /schemes/{scheme_id}` — Detailed rules, document checklist, application steps, and source metadata
- `POST /eligibility/evaluate` — Deterministic profile evaluation (`PASS`/`FAIL`/`UNKNOWN` + outcome)
- `POST /schemes/compare` — Side-by-side comparison for 2 to 4 schemes
- `GET /retrieval/search` — Metadata-filtered semantic FAISS search
- `POST /chat/ask` — Grounded bilingual RAG Q&A with official PDF citations

---

## Local Setup & Running the Application

### Prerequisites
- Python 3.11+
- (Optional) A Google Gemini API key for LLM synthesis in `Ask SchemeSaathi` (all browsing, comparison, deterministic eligibility checks, and semantic retrieval run without a key).

### Fresh Clone Installation (Windows PowerShell / Linux / macOS)

```powershell
# 1. Clone and enter project
git clone https://github.com/mehuldangda/SchemeSaathi.git
cd SchemeSaathi

# 2. Create & activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1       # Linux/macOS: source .venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Configure environment variables
Copy-Item .env.example .env        # Linux/macOS: cp .env.example .env
# Edit .env to set GEMINI_API_KEY=<your-key> and GEMINI_MODEL=gemini-3.5-flash-lite

# 5. Seed SQLite & build/verify FAISS index
python -m app.backend.database.seed
python -m app.ingestion.build_vector_index

# 6. Run Backend (Terminal 1)
uvicorn app.backend.main:app --host 127.0.0.1 --port 8000

# 7. Run Frontend (Terminal 2)
streamlit run app/frontend/streamlit_app.py --server.port 8501
```

Open `http://127.0.0.1:8501` in your browser (or `http://127.0.0.1:8000/docs` for Swagger UI).

---

## Automated Testing & Retrieval Benchmark

Run the full Pytest suite (uses mocked LLM responses—zero Gemini quota consumed):

```powershell
pytest -v tests/
```

**Observed result:** **`22 passed in 13.03s`** covering deterministic rules & boundaries (`test_eligibility.py`), PyMuPDF page preservation & scan detection (`test_ingestion.py`), FAISS save/load/filtering & mocked Gemini fallbacks (`test_retrieval.py`), manifest & SQLite seeding (`test_schemes.py`), all 7 FastAPI routes (`test_api.py`), and headless Streamlit `AppTest` rendering across all 4 tabs (`test_frontend.py`).

Run the retrieval benchmark across the 10-query bilingual evaluation dataset (`tests/eval_dataset.json`):

```powershell
python scripts/evaluate_retrieval.py
```

**Observed result (`top_k=5`):** **`10/10` Hit@5 (`hit_rate = 1.0`), `MRR = 0.85`** across 9 English and 1 Hindi query.  
*(Note: Hit@5 and MRR measure document retrieval performance on this 10-query evaluation set—not overall chatbot answer accuracy.)*

---

## Deployment Options

Detailed step-by-step hosting instructions and verified memory limits (~700–900 MB RSS for PyTorch + MiniLM) are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md):
- **Docker Compose (`docker-compose.yml`):** Separate `backend` (`:8000`, healthchecked) and `frontend` (`:8501`) services (`docker compose up --build`).
- **Single Container / Render (`Dockerfile`, `render.yaml`):** Starts FastAPI internally and exposes Streamlit on `$PORT` via `scripts/docker_entrypoint.sh` (use Render Starter 2 GB+ RAM; 512 MB Free tier is insufficient for PyTorch embeddings).
- **Split Free-Tier Cloud:** Host FastAPI on **Hugging Face Spaces (CPU Basic, 16 GB RAM)** and the lightweight REST-only frontend on **Streamlit Community Cloud** with `BACKEND_URL` in Streamlit Secrets (`.streamlit/secrets.toml.example`).

---

## Privacy & Security Measures

- **No Sensitive Personal Identifiers:** Never requests Aadhaar numbers, bank accounts, passwords, or certificate IDs.
- **Session-Only Profiles:** Profile state remains in `st.session_state`, never written to SQLite or forwarded to Gemini.
- **Backend-Only Secrets:** `GEMINI_API_KEY` stays strictly in backend `.env`/secrets (excluded via `.gitignore` and `.dockerignore`).
- **Input Validation & Injection Guard:** Pydantic enforces numeric bounds and `"Prefer not to say"` normalization; retrieved document text is sandboxed inside `<RETRIEVED_CONTEXT>` tags.

---

## Limitations & Future Improvements

- **Limitations:** 3 Rajasthan SJE schemes backed only by un-OCRed scanned PDFs are excluded; dense-only FAISS retrieval may miss exact circular memo codes; 10-query benchmark is a baseline regression check rather than an exhaustive evaluation; free 512 MB PaaS tiers cannot hold PyTorch + SentenceTransformers in memory.
- **Future Improvements:** Add hybrid BM25 + FAISS retrieval (Reciprocal Rank Fusion), carefully audited OCR pipelines where official portals provide only scanned images, expanded state-scheme coverage, and automated circular freshness checks.

---

## Documentation & Interview Study Material

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System design & component separation
- [docs/DATA_SOURCES_AND_PIPELINE.md](docs/DATA_SOURCES_AND_PIPELINE.md) — Portal verification, audit exclusions & PDF pipeline
- [docs/ELIGIBILITY_ENGINE.md](docs/ELIGIBILITY_ENGINE.md) — Operators, `ALL`/`ANY` tree logic & `UNKNOWN` guarantees
- [docs/RAG_EXPLAINED.md](docs/RAG_EXPLAINED.md) — Chunking, 384-d embeddings, FAISS & prompt grounding
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) — Endpoint specifications & payload examples
- [docs/PROJECT_WALKTHROUGH.md](docs/PROJECT_WALKTHROUGH.md) — File-by-file codebase guide
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) — Docker, Render, Streamlit Cloud & local runbooks
- [docs/SchemeSaathi_Complete_Study_Guide.docx](docs/SchemeSaathi_Complete_Study_Guide.docx) ([Markdown](docs/SchemeSaathi_Complete_Study_Guide.md)) — 12-chapter complete B.Tech study guide
- [docs/SchemeSaathi_Interview_QA.docx](docs/SchemeSaathi_Interview_QA.docx) ([Markdown](docs/SchemeSaathi_Interview_QA.md)) — Comprehensive placement interview Q&A
- [docs/SCHEMESAATHI_RESUME_BULLETS.md](docs/SCHEMESAATHI_RESUME_BULLETS.md) — ATS-friendly 4-bullet & 3-bullet resume entries

---

## Author & Contact

**Made by Mehul Dangda** · B.Tech IT Undergrad · SKIT Jaipur  
- **GitHub:** https://github.com/mehuldangda  
- **Portfolio:** https://mehuldangda.vercel.app/  
- **LinkedIn:** https://linkedin.com/in/mehuldangda  
- **Email:** mehuldangda@gmail.com  
