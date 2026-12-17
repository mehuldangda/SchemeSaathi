# SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant

> **Disclaimer:** SchemeSaathi is an independent final-year B.Tech educational project and is **not** an official Government of India or Government of Rajasthan portal. Eligibility assessments are preliminary and informational only; always verify final rules, deadlines, and benefits with the responsible government department.

---

## Overview

Citizens and students often struggle to discover relevant government schemes and decode dense official PDFs. **SchemeSaathi** solves this by combining **two independent systems**:

1. **Deterministic Rule-Based Eligibility Engine** (`app/backend/services/eligibility_engine.py`): Evaluates a non-PII user profile against structured JSON rules stored in SQLite (`PASS` / `FAIL` / `UNKNOWN`). The LLM never determines eligibility.
2. **Document-Grounded RAG Assistant — "Ask SchemeSaathi"** (`app/backend/services/rag_service.py`): Retrieves passages from downloaded official PDFs and portal pages using multilingual Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`) + FAISS, and generates grounded English/Hindi explanations via the Gemini API with verifiable source and page citations.

---

## Key Features

- **Landing Page & Live System Health**: Overview of verified schemes, indexed chunks, and Gemini availability with a "Find Relevant Schemes" call to action.
- **Privacy-First User Profile**: Session-only (`st.session_state`) profile form with `"Prefer not to say"` options, Edit/Reset controls, and zero collection of Aadhaar, bank accounts, passwords, or certificate IDs.
- **Scheme Discovery & Filters**: Filter Central Government and Rajasthan Government schemes by level, state/scope, category, and deterministic eligibility outcome.
- **Explainable Eligibility Breakdown**: Displays exact `PASS` / `FAIL` / `UNKNOWN` status per condition, user-provided value vs required condition, and official source references—never treating missing data or unverified rules as passing.
- **Scheme Details & Interactive Document Checklist**: Separates *Officially required*, *Conditional*, and *Unconfirmed* documents alongside verified application steps, deadlines, and source provenance.
- **Ask SchemeSaathi (RAG Chat)**: Bilingual (English & Hindi) Q&A with scheme/level metadata filtering, genuine document/page citations, prompt-injection defense, and graceful fallback when `GEMINI_API_KEY` is missing or rate-limited.
- **Side-by-Side Scheme Comparison**: Compare 2–4 schemes across benefits, eligibility, documents, application steps, and official links.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Streamlit (`1.68.0`), Altair (`6.4.0`) |
| **Backend & Validation** | FastAPI (`0.168.1`), Uvicorn (`0.58.0`), Pydantic (`2.14.4`), Pydantic Settings (`2.16.4`) |
| **RAG & AI** | LangChain (`1.7.0`), `langchain-text-splitters` (`1.2.0`), `langchain-google-genai` (`4.6.0`), `google-genai` (`3.11.0`), Sentence Transformers (`6.3.0`), FAISS (`1.16.1`) |
| **Database** | SQLite (`data/processed/schemesaathi.db`) |
| **Document Processing** | PyMuPDF (`2.2`), BeautifulSoup4 (`4.15.0`), lxml (`6.2.1`), Requests (`2.34.2`), Pandas (`3.1.2`) |
| **Testing & API Tooling** | Pytest (`9.2.0`), HTTPX (`0.29.0`), Postman Collection (`docs/SchemeSaathi.postman_collection.json`) |

---

## Architecture Diagram

```
Streamlit Frontend (app/frontend/streamlit_app.py)
        |
        | HTTP REST API (app/frontend/api_client.py)
        v
FastAPI Backend (app/backend/main.py, api/routes.py)
        |
        +------------------------------+
        |                              |
        v                              v
Eligibility Engine               RAG Pipeline
(eligibility_engine.py)          (rag_service.py + retrieval_service.py)
        |                              |
        |                        SentenceTransformers + FAISS
        |                        + LangChain + Gemini API
        v                              |
SQLite Database <----------------------+
(data/processed/schemesaathi.db)
```

---

## Folder Structure

```
SchemeSaathi/
├── app/
│   ├── frontend/
│   │   ├── streamlit_app.py        # Main Streamlit navigation entrypoint
│   │   ├── api_client.py           # HTTPX REST client for FastAPI
│   │   ├── app_pages/              # home, find_schemes, scheme_details, ask_assistant, compare_schemes, about
│   │   └── components/             # profile_form.py, scheme_cards.py
│   ├── backend/
│   │   ├── main.py                 # FastAPI app & lifespan initialization
│   │   ├── config.py               # .env Settings loader
│   │   ├── api/routes.py           # REST API endpoints
│   │   ├── schemas/                # Pydantic models (scheme, profile, chat)
│   │   ├── database/               # SQLite schema & seeder
│   │   └── services/               # eligibility_engine, retrieval_service, rag_service, scheme_service
│   ├── ingestion/
│   │   ├── extractors/             # pdf_extractor.py (PyMuPDF), html_extractor.py (BS4)
│   │   ├── cleaner.py              # Text normalization
│   │   ├── chunking.py             # Page-preserving RecursiveCharacterTextSplitter
│   │   ├── embeddings.py           # Multilingual SentenceTransformer wrapper
│   │   ├── download_official_docs.py
│   │   ├── build_manifest.py
│   │   └── build_vector_index.py
│   └── prompts/rag_prompts.py
├── data/
│   ├── raw_documents/              # 41 downloaded official PDFs & HTML snapshots
│   ├── metadata/schemes_manifest.json
│   ├── processed/schemesaathi.db
│   └── vector_store/               # index.faiss + chunks_metadata.json + index_manifest.json
├── docs/                           # Architecture, RAG, Eligibility, Learning Guide, Interview Prep, Walkthrough
├── scripts/
│   ├── evaluate_retrieval.py       # Retrieval Hit@5 & MRR evaluator
│   └── run_local.ps1               # Windows one-command launcher
├── tests/                          # Pytest unit, API, retrieval, and AppTest UI tests
├── .streamlit/config.toml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Running Locally

### 1. Create Virtual Environment & Install Dependencies
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
```powershell
Copy-Item .env.example .env
```
Open `.env` and add your Google AI Studio Gemini API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```
> **Note:** Leaving `GEMINI_API_KEY` blank is fully supported—scheme browsing, rule-based eligibility evaluation, comparison, and semantic document retrieval still run normally without fabricating AI answers.

### 3. Data Ingestion & Database Seeding (Already Pre-Built in Workspace)
To refresh official documents, re-seed SQLite, or rebuild the FAISS index:
```powershell
python -m app.ingestion.download_official_docs
python -m app.backend.database.seed
python -m app.ingestion.build_vector_index
```

### 4. Run Backend & Frontend
**Option A — Two terminals:**
```powershell
# Terminal 1: FastAPI Backend (http://127.0.0.1:8000, Swagger at /docs)
.venv\Scripts\python.exe -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Streamlit Frontend (http://localhost:8501)
.venv\Scripts\python.exe -m streamlit run app/frontend/streamlit_app.py --server.port 8501
```
**Option B — One-command Windows launcher:**
```powershell
.\scripts\run_local.ps1
```

---

## API Endpoints (Postman-Compatible)

Import `docs/SchemeSaathi.postman_collection.json` or inspect Swagger UI at `http://127.0.0.1:8000/docs`:
- `GET /health` — Backend, SQLite, FAISS vector store, and Gemini readiness
- `GET /schemes` — Filterable list of schemes
- `GET /schemes/{scheme_id}` — Full details, rules, document checklist, provenance
- `POST /eligibility/evaluate` — Deterministic profile evaluation (`PASS`/`FAIL`/`UNKNOWN`)
- `POST /schemes/compare` — Side-by-side comparison of 2–4 schemes
- `GET /retrieval/search` — Direct FAISS semantic search
- `POST /chat/ask` — Document-grounded RAG assistant with citations

---

## Testing & Retrieval Evaluation

```powershell
# Run full automated test suite (eligibility, ingestion, SQLite, retrieval/RAG, FastAPI, Streamlit AppTest)
.venv\Scripts\pytest.exe -v tests/

# Run retrieval evaluation on 10 representative English & Hindi queries
$env:PYTHONPATH="."; .venv\Scripts\python.exe scripts/evaluate_retrieval.py
```

On the 10-query `tests/eval_dataset.json` benchmark (`top_k=5`), semantic retrieval over the 1,498-chunk FAISS index achieved **10/10 Hit@5 (100%)** and **MRR = 0.925**.

---

## Limitations & Future Improvements

- **Scanned Image PDFs**: Three archived Rajasthan SJE circular PDFs (`202107061215060698.pdf`, `202107061604065219.pdf`, `202308212258132944.pdf`) and one NSP FAQ PDF (`NMSSS_FAQ.pdf`) are image-only scans with zero embedded text. PyMuPDF logs these honestly, and SchemeSaathi marks unverified rules as `partially_verified` or `unverified` (`Unable to determine`) rather than guessing. Adding OCR (e.g., Tesseract) is a planned future improvement.
- **Dense-Only Retrieval**: Adding hybrid BM25 + FAISS search can further improve exact circular number and code matching.
- **Institutional Lists**: Membership in notified Top-50 NIRF/THE/AISHE institute lists is stated in scheme notes and must be confirmed by the applicant.

---

## Further Reading
- [Architecture Overview](docs/ARCHITECTURE.md)
- [RAG Pipeline Explained](docs/RAG_EXPLAINED.md)
- [Eligibility Engine Design](docs/ELIGIBILITY_ENGINE.md)
- [Technology Learning Guide](docs/LEARNING_GUIDE.md)
- [Interview Preparation Q&A](docs/INTERVIEW_PREPARATION.md)
- [Codebase Walkthrough](docs/PROJECT_WALKTHROUGH.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
