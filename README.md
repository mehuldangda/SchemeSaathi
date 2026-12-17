# SchemeSaathi

**AI-Powered Government Scheme Discovery & Eligibility Assistant (Central Government & Rajasthan)**

SchemeSaathi helps students and citizens discover relevant Central Government and Rajasthan State schemes from minimal profile inputs, verify scheme-specific eligibility rules deterministically, inspect required document checklists, compare schemes side-by-side, and ask questions in clear English grounded in official government PDFs with verifiable page citations.

> **Disclaimer:** SchemeSaathi is an independent educational project, not an official government portal. Eligibility results are preliminary and informational. Always verify final requirements, benefits, deadlines, and approvals with the responsible government department.

---

## Table of Contents

- [Project Overview & Problem Statement](#project-overview--problem-statement)
- [Main Features](#main-features)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Scheme Discovery & Eligibility Workflow](#scheme-discovery--eligibility-workflow)
- [RAG Pipeline](#rag-pipeline)
- [Project Folder Structure](#project-folder-structure)
- [Local Setup & GROQ_API_KEY Configuration](#local-setup--groq_api_key-configuration)
- [How to Run the Application Locally](#how-to-run-the-application-locally)
- [GitHub Actions Keep-Alive Workflow](#github-actions-keep-alive-workflow)
- [API Endpoints](#api-endpoints)
- [Official Data & Limitations](#official-data--limitations)
- [Author](#author)

---

## Project Overview & Problem Statement

Finding applicable government scholarships and welfare schemes is difficult because official circulars live across separate portals (`scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, `sje.rajasthan.gov.in`) in lengthy PDF documents. Meanwhile, asking a general AI chatbot *"Am I eligible for this scheme?"* often yields guessed income cutoffs or wrong approvals when user details are missing.

SchemeSaathi solves this by keeping **eligibility evaluation** and **document Q&A** strictly separate:
1. **Discovery-First Rule Engine (No LLM):** Evaluates partial user inputs against **19 verified active schemes** using structured Python rules stored in SQLite, asking only unresolved scheme-specific follow-up questions when checking a selected scheme.
2. **Document-Grounded RAG (`Ask SchemeSaathi`):** Retrieves official PDF passages from FAISS using Sentence Transformers embeddings and uses Groq API (`ChatGroq`) to generate English explanations with page-number citations.

---

## Main Features

- **4-Tab Interface (`Home`, `Find Schemes`, `Ask SchemeSaathi`, `Compare Schemes`):** Clean navigation with a custom logo, browser favicon, and top-right Light/Dark theme toggle across desktop and mobile viewports.
- **Discovery-First Profile & Follow-Up Questions:** Start with just your **State of residence** (plus optional Age, Social category, Student status, and Annual family income). Relevant schemes appear clearly while ineligible schemes sit inside a collapsed section. Clicking **Check Eligibility** asks only the missing fields needed for that scheme.
- **Scheme Details & Document Checklist:** Shows official benefits, verification notes, interactive *Officially required* / *Conditional* checklists, and PDF links.
- **Ask SchemeSaathi (English Q&A):** Includes 10 verified clickable FAQ quick-questions (`6` shown initially + *Show more*) backed by FAISS retrieval and Groq API, citing source PDFs and page numbers. If `GROQ_API_KEY` is missing or an upstream API error occurs, retrieved official passages and citations still remain visible.
- **Side-by-Side Comparison:** Compares 2 to 4 schemes across benefits, eligibility rules, required documents, and application steps.

---

## Screenshots

| Home Landing (Light Mode) | Home Landing (Dark Mode) |
|---|---|
| ![Home Light](docs/screenshots/01_home_landing.png) | ![Home Dark](docs/screenshots/02_home_dark_mode.png) |

| Discovery-First Results | Ask SchemeSaathi (`openai/gpt-oss-120b`) |
|---|---|
| ![Discovery Results](docs/screenshots/03_discovery_first_results.png) | ![Ask Groq Live](docs/screenshots/07_ask_groq_live.png) |

---

## Technology Stack

- **Language:** Python 3.11
- **Frontend:** Streamlit (`1.68.0`), HTTPX (`0.29.0`)
- **Backend:** FastAPI (`0.168.1`), Uvicorn (`0.58.0`), Pydantic (`2.14.4`)
- **RAG & AI:** LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-groq`), Groq API (`openai/gpt-oss-120b`), Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`), FAISS (`faiss-cpu`)
- **Database & PDF Processing:** SQLite (`sqlite3`), PyMuPDF (`pymupdf`)

---

## Architecture

```text
Streamlit Frontend (:8501)
   |-- HTTP REST JSON via HTTPX (app/frontend/api_client.py)
   v
FastAPI Backend (:8000)
   |-- Discovery & Rule Eligibility Engine (Zero LLM) -> SQLite (schemesaathi.db)
   |-- RAG Service (LangChain + ChatGroq) -> FAISS (index.faiss) + Sentence Transformers (384-d)
```

Streamlit handles user interaction only and communicates exclusively with FastAPI over HTTP (`BACKEND_URL`), keeping SQLite access, FAISS retrieval, and `GROQ_API_KEY` strictly on the backend.

---

## Scheme Discovery & Eligibility Workflow

1. **Minimal Discovery Profile:** Users enter their **State of residence** (or *Central Schemes Only*) and optional Age, Social category, Student status, and Annual family income. Missing inputs remain `UNKNOWN` (blank income never defaults to `0`).
2. **Deterministic Classification:** `discovery_service.py` and `eligibility_engine.py` evaluate `LeafRule` and nested `ALL`/`ANY` `RuleGroup` trees across 9 safe comparison operators (zero `eval()`), classifying schemes into *Matches Your Profile*, *May Apply — More Details Needed*, *Not Eligible / Does Not Match*, and *Unable to Assess*.
3. **Targeted Follow-Up Questions:** Selecting a scheme and clicking **Check Eligibility** inspects unresolved `UNKNOWN` nodes via `field_registry.py` and prompts only for fields needed to complete that scheme.

---

## RAG Pipeline

1. **Extraction (`pdf_extractor.py`):** PyMuPDF extracts embedded text page-by-page (`1`-based `page_number`) across **33 verified official PDFs** (~39.5 MB) and flags empty/scanned pages.
2. **Cleaning & Chunking (`cleaner.py`, `chunking.py`):** Normalizes text and runs LangChain `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) within each page independently -> **1,434 indexed chunks**.
3. **Embeddings & Vector Store (`embeddings.py`, `build_vector_index.py`):** Encodes chunks into L2-normalized `384`-dimensional vectors with Sentence Transformers and stores them in `faiss.IndexFlatIP` alongside `chunks_metadata.json`.
4. **Retrieval & Grounded Generation (`retrieval_service.py`, `rag_service.py`):** Searches FAISS with optional scheme/level filtering, enforces a `0.25` similarity floor (`MIN_EVIDENCE_SCORE`), wraps passages inside `<RETRIEVED_CONTEXT>`, calls `ChatGroq` via LangChain (`prompt | llm | StrOutputParser()`), and constructs deduplicated `[Source N]` citations from chunk metadata in Python.

---

## Project Folder Structure

```text
SchemeSaathi/
├── app/
│   ├── backend/
│   │   ├── api/routes.py                  # REST endpoints (/health, /schemes, /eligibility/*, /chat/ask)
│   │   ├── database/{db.py,seed.py}       # SQLite schema and manifest seeder
│   │   ├── schemas/{profile,scheme,chat}.py
│   │   ├── services/
│   │   │   ├── discovery_service.py       # Two-stage discovery and unresolved field walker
│   │   │   ├── eligibility_engine.py      # Deterministic ALL/ANY rule evaluator
│   │   │   ├── field_registry.py          # Follow-up question definitions
│   │   │   ├── rag_service.py             # ChatGroq orchestration, retries & citations
│   │   │   ├── retrieval_service.py       # FAISS IndexFlatIP metadata-filtered search
│   │   │   └── scheme_service.py          # SQLite scheme queries
│   │   ├── config.py                      # Environment settings (.env)
│   │   └── main.py                        # FastAPI entry point
│   ├── frontend/
│   │   ├── assets/                        # Brand logo SVG/PNG & browser favicon
│   │   ├── app_pages/{home,find_schemes,ask_assistant,compare_schemes}.py
│   │   ├── components/{layout,profile_form,scheme_cards,styles}.py
│   │   ├── api_client.py                  # HTTPX REST client
│   │   ├── site_config.py                 # Branding, footer links, disclaimers
│   │   └── streamlit_app.py               # App entrypoint and 4-tab navigation
│   ├── ingestion/                         # Official PDF downloader, PyMuPDF extractor, chunker & index builder
│   └── prompts/rag_prompts.py             # Grounded English-only RAG prompt template
├── data/
│   ├── raw_documents/                     # 33 verified official PDFs
│   ├── archived_documents/                # Excluded scanned/incomplete circulars
│   ├── metadata/{schemes_manifest.json,excluded_schemes_audit.json}
│   ├── processed/schemesaathi.db          # SQLite database (19 verified schemes)
│   └── vector_store/                      # index.faiss, chunks_metadata.json, index_manifest.json
├── docs/                                  # Architecture, RAG, API, and workflow docs + screenshots
├── scripts/{evaluate_retrieval.py,run_local.ps1}
├── tests/                                 # Internal verification checks & retrieval dataset
├── run.bat                                # Windows one-click Backend + Frontend launcher
├── .env.example
├── .gitignore
└── requirements.txt
```

---

## Local Setup & `GROQ_API_KEY` Configuration

### 1. Clone and Install Dependencies
```powershell
git clone https://github.com/mehuldangda/SchemeSaathi.git
cd SchemeSaathi
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure `.env`
Get a Groq API key from `https://console.groq.com/keys`, copy `.env.example` to `.env`, and add your key:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```
- `.env` is listed in `.gitignore` so your API key is never committed to Git.
- If `GROQ_API_KEY` is left blank, Discovery, Eligibility Verification, Scheme Comparison, and semantic FAISS retrieval still run normally while AI synthesis stays paused.

### 3. Initialize SQLite & FAISS Index (if needed)
```powershell
python -m app.backend.database.seed
python -m app.ingestion.build_vector_index
```

---

## How to Run the Application Locally

- **Windows One-Click Launcher:** Double-click `run.bat` in File Explorer (starts both FastAPI on `http://127.0.0.1:8000` and Streamlit on `http://localhost:8501`).
- **Manual Two-Terminal Launch:**
  ```powershell
  # Terminal 1 (Backend)
  uvicorn app.backend.main:app --host 127.0.0.1 --port 8000

  # Terminal 2 (Frontend)
  streamlit run app/frontend/streamlit_app.py --server.port 8501
  ```
- Open **`http://localhost:8501`** in your browser (`http://127.0.0.1:8000/docs` opens FastAPI Swagger docs).

---

## GitHub Actions Keep-Alive Workflow

SchemeSaathi includes a lightweight keep-alive workflow ([`.github/workflows/keep_alive.yml`](.github/workflows/keep_alive.yml)) that sends an HTTP `GET` request via `curl` every **6 hours** (`0 */6 * * *`) to prevent your deployed Streamlit frontend from idling.

1. **Configure `STREAMLIT_APP_URL`:** Go to your GitHub repository **Settings → Secrets and variables → Actions → Variables → New repository variable**, set the name to `STREAMLIT_APP_URL`, and paste your deployed Streamlit app URL (e.g., `https://your-app.streamlit.app`).
2. **Run Manually:** Open the **Actions** tab → select **Keep Streamlit App Alive** → click **Run workflow** (uses `workflow_dispatch`). If `STREAMLIT_APP_URL` is not set yet, the workflow logs a warning and exits cleanly without failing.

---

## API Endpoints

- `GET /health` — Backend readiness, scheme count (`19`), chunk count (`1,434`), and Groq status
- `GET /schemes` — List/filter active schemes
- `GET /schemes/{scheme_id}` — Detailed rules, checklist, steps, and PDF metadata
- `POST /eligibility/discover` — Minimal-profile Discovery classification
- `POST /eligibility/check/{scheme_id}` — Targeted check with unresolved follow-up fields
- `POST /eligibility/evaluate` — Batch rule evaluation
- `POST /schemes/compare` — Side-by-side comparison (`2`–`4` schemes)
- `GET /retrieval/search` — Semantic FAISS vector search
- `POST /chat/ask` — Grounded English RAG Q&A via Groq API

---

## Official Data & Limitations

- **Active Dataset:** **19 verified active schemes** (**16 Central**, **3 Rajasthan**) across **33 official PDFs** sourced from `scholarships.gov.in`, `myscheme.gov.in`, `hte.rajasthan.gov.in`, and `sje.rajasthan.gov.in`.
- **Excluded Circulars:** 3 scanned-only Rajasthan SJE schemes and 1 scanned NMMSS FAQ PDF (0 extractable text via PyMuPDF without OCR) were archived under `data/archived_documents/` and recorded in [data/metadata/excluded_schemes_audit.json](data/metadata/excluded_schemes_audit.json).
- **Limitations:** Scanned-image PDFs without embedded text require OCR in future work; dense vector search can occasionally miss exact circular memo numbers; final eligibility verification always rests with the responsible government portal/institution.

---

## Author

**Made by Mehul Dangda** · B.Tech IT Undergrad · SKIT Jaipur  
- **GitHub:** https://github.com/mehuldangda  
- **Portfolio:** https://mehuldangda.vercel.app/  
- **LinkedIn:** https://linkedin.com/in/mehuldangda  
- **Email:** mehuldangda@gmail.com  
