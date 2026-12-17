# SchemeSaathi

**AI-Powered Government Scheme Discovery & Eligibility Assistant (Central Government & Rajasthan)**

SchemeSaathi helps students and citizens discover relevant Central Government and Rajasthan State schemes from minimal profile inputs, complete targeted scheme-specific eligibility checks deterministically, inspect required document checklists, compare schemes side-by-side, and ask English or Hindi questions grounded in official government PDFs via **FAISS** and **Groq API (`ChatGroq`)** with exact page citations.

> **Disclaimer:** SchemeSaathi is an independent educational project, not an official government portal. Eligibility results are preliminary and informational. Always verify final requirements, benefits, deadlines, and approvals with the responsible government department.

---

## Table of Contents

- [Project Overview & Problem Statement](#project-overview--problem-statement)
- [Main Features](#main-features)
- [Screenshots](#screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Discovery-First Eligibility Workflow](#discovery-first-eligibility-workflow)
- [RAG Pipeline & Groq API Integration](#rag-pipeline--groq-api-integration)
- [Official Data Sources & Verification Audit](#official-data-sources--verification-audit)
- [Project Structure](#project-structure)
- [Local Setup & Running (`GROQ_API_KEY`)](#local-setup--running-groq_api_key)
- [REST API Endpoints](#rest-api-endpoints)
- [Automated Testing & Retrieval Benchmark](#automated-testing--retrieval-benchmark)
- [Hosting Instructions](#hosting-instructions)
- [Privacy, Limitations & Future Improvements](#privacy-limitations--future-improvements)
- [Documentation & Interview Guides](#documentation--interview-guides)
- [Author](#author)

---

## Project Overview & Problem Statement

Discovering Indian government schemes is difficult because official eligibility guidelines are scattered across separate portals (`scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`) in multi-page circulars. Meanwhile, asking a generic AI chatbot *"Am I eligible for scholarship X?"* frequently leads to hallucinated income thresholds, broken links, or confident approval guesses when key details are omitted.

SchemeSaathi solves this by keeping **rule evaluation** and **text generation** strictly separate:
1. **Discovery-First Deterministic Engine (Zero LLM):** Evaluates partial/minimal user inputs across **19 verified active schemes** using three-valued (`PASS` / `FAIL` / `UNKNOWN`) recursive logic stored in SQLite, then asks **only** the missing fields required for a selected scheme.
2. **Document-Grounded RAG (`Ask SchemeSaathi`):** Embeds English/Hindi queries locally (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d), retrieves relevant passages from **1,434 page-preserved chunks** across **33 verified official PDFs** in FAISS, and calls **Groq (`ChatGroq`)** to explain answers strictly from retrieved passages with `[Source N]` page citations.

---

## Main Features

- **Custom Branding & Theme Toggle:** Features the custom SchemeSaathi SVG/PNG/ICO brand identity (`app/frontend/assets/`), browser tab title (`SchemeSaathi | Government Scheme Assistant`), and a top-right **Light / Dark mode** toggle persisting across all pages.
- **Responsive Across Desktop, Tablet & Mobile:** Verified without horizontal overflow across `360x800`, `390x844`, `768x1024`, `1024x768`, `1280x800`, and `1440x900`.
- **4-Tab Guided Navigation:** `Home`, `Find Schemes`, `Ask SchemeSaathi`, and `Compare Schemes`.
- **Discovery-First Profile & Targeted Follow-Up:** Discover schemes with just your **State of residence** (plus 4 optional fields: Age, Social category, Student status, Annual family income—never defaulting blank income to `0`). Clicking **Check Eligibility** asks only the unresolved fields required for that scheme (`FIELD_REGISTRY`), skipping failed or resolved `ANY` branches.
- **Categorized Results & Inline Checklists:** Separates *Matches Your Profile*, *May Apply — More Details Needed*, *Not Eligible / Does Not Match* (collapsed), and *Unable to Assess*, plus interactive *Officially required* / *Conditional* / *Not confirmed* document checklists.
- **Bilingual Grounded Q&A & FAQ Chips:** Includes 10 verified clickable FAQ quick-questions (`6` displayed initially + *Show more*) that execute real FAISS + Groq RAG calls (no canned answers), plus typed error handling that preserves retrieved PDF citations during API outages or missing keys.
- **Side-by-Side Scheme Comparison:** Wrapped HTML comparison of 2–4 schemes across benefits, income limits, eligibility, and documents.

---

## Screenshots

| Home Landing (Light Mode) | Home Landing (Dark Mode) |
|---|---|
| ![Home Light](docs/screenshots/01_home_landing.png) | ![Home Dark](docs/screenshots/02_home_dark_mode.png) |

| Discovery-First Results (`State Only`) | Scheme-Specific Check Eligibility |
|---|---|
| ![Discovery Results](docs/screenshots/03_discovery_first_results.png) | ![AICTE Pragati Check](docs/screenshots/04_pragati_followup.png) |

| Ask SchemeSaathi FAQ Prompts (Light) | Citations & Footer (Dark Mode) |
|---|---|
| ![Ask FAQ Light](docs/screenshots/05_ask_faq_light.png) | ![Ask Dark Citations](docs/screenshots/06_ask_dark_citations.png) |

| Live Groq RAG Q&A (`openai/gpt-oss-120b`) | Mobile Responsive (`390x844`) |
|---|---|
| ![Ask Groq Live](docs/screenshots/07_ask_groq_live.png) | ![Mobile 390x844](docs/screenshots/08_mobile_390x844.png) |

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Language** | Python 3.11 |
| **Frontend** | Streamlit (`1.68.0`), Pillow (asset generation), Pandas, HTTPX (`0.29.0`) |
| **Backend & Validation** | FastAPI (`0.168.1`), Uvicorn (`0.58.0`), Pydantic v2 (`2.14.4`), `pydantic-settings` |
| **RAG, Embeddings & LLM** | LangChain (`1.7.0`), `langchain-groq` (`1.2.1`), `groq` (`1.7.0` — `GROQ_MODEL=openai/gpt-oss-120b`), Sentence Transformers (`6.3.0`, `paraphrase-multilingual-MiniLM-L12-v2`), FAISS (`faiss-cpu==1.16.1`) |
| **Database & Extraction** | SQLite (`sqlite3`), PyMuPDF (`pymupdf==2.2`) |
| **Testing & Packaging** | Pytest (`9.2.0`), FastAPI `TestClient`, Docker, Docker Compose, Render Blueprint |

---

## System Architecture

```mermaid
flowchart TB
    U["User Browser (360px - 1440px · Light / Dark Mode)"] --> FE["Streamlit Frontend (:8501)<br/>4 Tabs: Home · Find Schemes · Ask SchemeSaathi · Compare Schemes<br/>Session-only UserProfile (st.session_state)"]
    FE -->|"HTTP REST JSON (api_client.py · BACKEND_URL)"| API["FastAPI Backend (:8000)<br/>9 REST Endpoints · Pydantic v2 + CORS"]
    API --> DISC["Discovery & Follow-Up Service<br/>(discovery_service.py + field_registry.py)"]
    DISC --> EE["Deterministic Eligibility Engine<br/>(eligibility_engine.py · Zero LLM · PASS/FAIL/UNKNOWN)"]
    API --> SS["Scheme Service<br/>(scheme_service.py)"]
    API --> RAG["RAG Pipeline Service<br/>(rag_service.py · Bounded Retry · Typed Error Mapping)"]
    EE --> DB[("SQLite DB<br/>data/processed/schemesaathi.db<br/>19 Schemes · 33 PDFs")]
    SS --> DB
    RAG --> RET["Retrieval Service<br/>(retrieval_service.py)"]
    RET --> ST["Sentence Transformers<br/>paraphrase-multilingual-MiniLM-L12-v2 (384-d)"]
    RET --> FAISS[("FAISS IndexFlatIP + chunks_metadata.json<br/>1,434 Chunks · Page-Preserved")]
    RAG -->|"ChatGroq (langchain-groq) when GROQ_API_KEY set & score >= 0.25"| GROQ["Groq API<br/>(openai/gpt-oss-120b)"]
```

---

## Discovery-First Eligibility Workflow

- **`POST /eligibility/discover` ([discovery_service.py](app/backend/services/discovery_service.py)):** Evaluates `LeafRule` + nested `ALL`/`ANY` `RuleGroup` trees across **9 operators** (`equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`) without `eval()`. Any blank field remains `UNKNOWN` (never `0` or `PASS`).
- **`POST /eligibility/check/{scheme_id}` ([field_registry.py](app/backend/services/field_registry.py)):** Inspects unresolved `UNKNOWN` nodes (ignoring resolved or failed branches inside `ANY` groups) and returns only the missing questions needed for that scheme. For example, selecting *AICTE Pragati (Technical Degree)* checks `gender` and `education_level`: `Male` immediately resolves to *Not Eligible*; `Female` prompts only for `education_level` and highlights official institute/DTE verification notes.

---

## RAG Pipeline & Groq API Integration

- **Embeddings vs. Generation:** `SentenceTransformer` (`paraphrase-multilingual-MiniLM-L12-v2`) handles local 384-d normalized multilingual embeddings in FAISS (`IndexFlatIP`); **Groq (`ChatGroq` via `langchain-groq`)** handles text generation strictly from `<RETRIEVED_CONTEXT>`.
- **Selected Model (`GROQ_MODEL=openai/gpt-oss-120b`):** Selected as Groq's active production flagship open-weight MoE model (`131,072` context window, strong English/Hindi prompt adherence) following the August 2026 deprecation of `llama-3.3-70b-versatile`. Fully configurable via `.env`.
- **Error Handling & Citations ([rag_service.py](app/backend/services/rag_service.py), [api_client.py](app/frontend/api_client.py)):** Frontend distinguishes `ConnectError`, `TimeoutException`, `RequestError`, invalid JSON, and HTTP errors cleanly (never labeling upstream Groq issues as backend connection failures). Backend runs at most 2 bounded retries with `Retry-After` support only on transient `429`/`5xx`/timeouts, immediately maps `401/403`, `404`, `400`, `413`, and preserves all PDF citations when LLM generation fails or `GROQ_API_KEY` is unset.

---

## Official Data Sources & Verification Audit

- **Active Verified Corpus ([schemes_manifest.json](data/metadata/schemes_manifest.json)):** **19 verified schemes** (**16 Central**, **3 Rajasthan**) backed by **33 official text-extractable PDFs** (`scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`).
- **Exclusions ([excluded_schemes_audit.json](data/metadata/excluded_schemes_audit.json)):** 3 Rajasthan SJE schemes (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 scanned FAQ (`central_nmmss_faq.pdf`) relied on un-OCRed scanned PDFs (0 extractable chars via PyMuPDF) or navigation-only ASP.NET links; archived cleanly in `data/archived_documents/`. HTML extraction (`beautifulsoup4`/`lxml`) was removed because all 19 verified schemes use official PDFs with page numbers.

---

## Project Structure

```text
SchemeSaathi/
├── app/
│   ├── backend/
│   │   ├── api/routes.py                  # 9 REST endpoints
│   │   ├── database/{db.py,seed.py}       # SQLite schema & seeding
│   │   ├── schemas/{profile,scheme,chat}.py
│   │   ├── services/
│   │   │   ├── discovery_service.py       # Three-valued Discovery + follow-up field resolver
│   │   │   ├── eligibility_engine.py      # Deterministic ALL/ANY evaluator (Zero LLM)
│   │   │   ├── field_registry.py          # Canonical follow-up field metadata (12 fields)
│   │   │   ├── rag_service.py             # ChatGroq + LangChain + bounded retry + citations
│   │   │   ├── retrieval_service.py       # FAISS IndexFlatIP + metadata filtering
│   │   │   └── scheme_service.py          # SQLite queries
│   │   ├── config.py                      # Env configuration (GROQ_*, BACKEND_URL, CORS, PORT)
│   │   └── main.py
│   ├── frontend/
│   │   ├── assets/                        # Custom logo SVG/PNG + favicon PNG/ICO
│   │   ├── app_pages/{home,find_schemes,ask_assistant,compare_schemes}.py
│   │   ├── components/{layout,profile_form,scheme_cards,styles}.py
│   │   ├── api_client.py                  # REST HTTP client with distinct connect/timeout errors
│   │   ├── site_config.py                 # Branding, assets, author links, disclaimers
│   │   └── streamlit_app.py               # 4-tab navigation, theme state & favicon config
│   ├── ingestion/                         # PyMuPDF PDF extractor, cleaner, chunking, FAISS builder
│   └── prompts/rag_prompts.py             # Bilingual injection-resistant system prompt
├── data/{raw_documents,archived_documents,metadata,processed,vector_store}/
├── docs/                                  # Technical docs, Word guides, resume bullets, screenshots
├── scripts/{docker_entrypoint.sh,evaluate_retrieval.py,run_local.ps1}
├── tests/                                 # 29 Pytest tests + 10-query retrieval benchmark
├── run.bat                                # Windows one-click Backend + Frontend launcher
├── Dockerfile / docker-compose.yml / render.yaml
├── .env.example / .dockerignore / .gitignore / requirements.txt
```

---

## Local Setup & Running (`GROQ_API_KEY`)

1. **Clone & Create Virtual Environment**
   ```powershell
   git clone https://github.com/mehuldangda/SchemeSaathi.git
   cd SchemeSaathi
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1       # Linux/macOS: source .venv/bin/activate
   pip install --upgrade pip && pip install -r requirements.txt
   ```
2. **Configure `GROQ_API_KEY`**
   Create a key at `https://console.groq.com/keys`, copy `.env.example` to `.env`, and configure:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL=openai/gpt-oss-120b
   ```
   *(If left blank, Scheme Discovery, Rule Evaluation, Checklists, Comparison, and FAISS Retrieval still work; Ask SchemeSaathi displays retrieved PDF excerpts with citations.)*
3. **Seed SQLite & Verify/Build FAISS Index**
   ```powershell
   python -m app.backend.database.seed
   python -m app.ingestion.build_vector_index
   ```
4. **Run Backend & Frontend**
   - **Windows Quick Start:** Double-click `run.bat` (starts FastAPI `:8000` + Streamlit `:8501`).
   - **Manual Two-Terminal Start:**
     ```powershell
     uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
     streamlit run app/frontend/streamlit_app.py --server.port 8501
     ```
   Visit `http://127.0.0.1:8501` (App) and `http://127.0.0.1:8000/docs` (Swagger API docs).

---

## REST API Endpoints

- `GET /health` — Backend status, loaded scheme count (`19`), chunk count (`1434`), `groq_configured`, `groq_model`
- `GET /schemes` — Filter active schemes (`government_level`, `state`, `category`, `search`)
- `GET /schemes/{scheme_id}` — Scheme details, rules, document checklist, official PDF provenance
- `POST /eligibility/discover` — Discovery-First classification + unresolved field specs
- `POST /eligibility/check/{scheme_id}` — Targeted check for one selected scheme
- `POST /eligibility/evaluate` — Full-profile batch deterministic evaluation
- `POST /schemes/compare` — Side-by-side comparison (`2`–`4` schemes)
- `GET /retrieval/search` — Metadata-filtered semantic FAISS search
- `POST /chat/ask` — Grounded RAG Q&A (`ChatGroq`) with citations and typed error codes

Postman collection: [docs/SchemeSaathi.postman_collection.json](docs/SchemeSaathi.postman_collection.json) · Schemas: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

---

## Automated Testing & Retrieval Benchmark

- **Automated Test Suite (`pytest -v tests/`):** Mocked LLM/REST tests covering Groq error classes (`429`, `401`, `404`, `400`, `413`, timeout, `503`), missing API key, Discovery-First state/ANY/ALL/AICTE Pragati/Rajasthan ST regressions, rule boundaries, PyMuPDF scan detection, all 9 REST routes, and Light/Dark headless UI `AppTest`.
- **Retrieval Benchmark (`python scripts/evaluate_retrieval.py` on `tests/eval_dataset.json`, `top_k=5`):** **`10/10` Hit@5 (`hit_rate = 1.0`), `MRR = 0.85`** across 9 English and 1 Hindi queries *(measures retrieval on the 10-query benchmark set, not overall chatbot answer accuracy)*.

---

## Hosting Instructions

Full specs, memory profile (~700–900 MB RSS for local PyTorch MiniLM), and secrets setup live in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md):
- **Docker Compose:** `docker compose up --build` (separates `backend :8000` and `frontend :8501`).
- **Render (`render.yaml`):** Docker service (`Starter` 2 GB+ plan recommended; 512 MB Free tier cannot hold PyTorch + MiniLM in RAM). Set `GROQ_API_KEY` as secret and `GROQ_MODEL=openai/gpt-oss-120b`.
- **Streamlit Community Cloud + Public FastAPI Host:** Host FastAPI on **Hugging Face Spaces (CPU Basic, 16 GB RAM)** with `GROQ_API_KEY` in backend secrets; host [streamlit_app.py](app/frontend/streamlit_app.py) on Streamlit Community Cloud with only `BACKEND_URL` in Streamlit Secrets (`.streamlit/secrets.toml.example`).

---

## Privacy, Limitations & Future Improvements

- **Privacy:** Session-only profiles (`st.session_state`), zero Aadhaar/bank/certificate inputs, backend-only `GROQ_API_KEY`, `.env` & `.venv` excluded from Git and Docker.
- **Limitations:** 3 image-only scanned Rajasthan circulars are excluded without OCR; dense-only FAISS can miss exact memo numbers; 10-query benchmark is a baseline regression check rather than an exhaustive evaluation.
- **Live Groq Verification:** Verified against `https://api.groq.com/openai/v1/models` (`openai/gpt-oss-120b` active): standalone generation (`968.3 ms`), English CSSS RAG (`generated`, genuine PDF page citations), Devanagari Hindi CSSS RAG (`generated`, non-hallucinating refusal when a clause isn't in top-k chunks), and out-of-scope `insufficient_evidence` gating.
- **Future Improvements:** Hybrid BM25 + FAISS retrieval, audited OCR pipeline for scanned state circulars, expanded multi-state schemes, and automated guideline freshness checks.

---

## Documentation & Interview Guides

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · [docs/DATA_SOURCES_AND_PIPELINE.md](docs/DATA_SOURCES_AND_PIPELINE.md) · [docs/ELIGIBILITY_ENGINE.md](docs/ELIGIBILITY_ENGINE.md) · [docs/RAG_EXPLAINED.md](docs/RAG_EXPLAINED.md) · [docs/API_REFERENCE.md](docs/API_REFERENCE.md) · [docs/PROJECT_WALKTHROUGH.md](docs/PROJECT_WALKTHROUGH.md) · [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- [docs/SchemeSaathi_Complete_Study_Guide.docx](docs/SchemeSaathi_Complete_Study_Guide.docx) ([Markdown](docs/SchemeSaathi_Complete_Study_Guide.md)) — 13-chapter B.Tech interview study guide
- [docs/SchemeSaathi_Interview_QA.docx](docs/SchemeSaathi_Interview_QA.docx) ([Markdown](docs/SchemeSaathi_Interview_QA.md)) — Technical Q&A with conceptual & interview-ready answers
- [docs/SCHEMESAATHI_RESUME_BULLETS.md](docs/SCHEMESAATHI_RESUME_BULLETS.md) — ATS-friendly 4-bullet & 3-bullet resume entries

---

## Author

**Made by Mehul Dangda** · B.Tech IT Undergrad · SKIT Jaipur  
- **GitHub:** https://github.com/mehuldangda  
- **Portfolio:** https://mehuldangda.vercel.app/  
- **LinkedIn:** https://linkedin.com/in/mehuldangda  
- **Email:** mehuldangda@gmail.com  
