# SchemeSaathi — ATS-Friendly Resume Content

## Project Header & Concise Description

**SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant** | *Python, FastAPI, Streamlit, Pydantic, LangChain, Groq API, Sentence Transformers, FAISS, PyMuPDF, SQLite*

One-line description: Full-stack CivicTech platform combining a Discovery-First deterministic eligibility rule engine (`PASS`/`FAIL`/`UNKNOWN`) with a bilingual (English/Hindi) FAISS + Groq RAG assistant grounded in official government PDF citations.

**Technology Stack Line:** `Python 3.11, FastAPI, Streamlit, Pydantic v2, LangChain (langchain-groq), Groq API (openai/gpt-oss-120b), Sentence Transformers, FAISS, PyMuPDF, SQLite, Pytest, HTTPX, Docker`

---

## Option A: Strong 4-Bullet Resume Version

**SchemeSaathi** | *Python, FastAPI, Streamlit, LangChain, Groq API, FAISS, PyMuPDF, SQLite*

- Architected a decoupled **FastAPI** and **Streamlit** application exposing **9 REST API endpoints** across **19 verified Central and Rajasthan government schemes** backed by **33 official PDF documents** stored in **SQLite**.
- Engineered a **Discovery-First** deterministic eligibility engine supporting **9 comparison operators** and recursive three-valued `ALL`/`ANY` logic (`PASS`/`FAIL`/`UNKNOWN`) with targeted scheme-specific follow-up resolution via a custom field registry.
- Built a page-preserving RAG pipeline using **PyMuPDF**, **LangChain (`langchain-groq`)**, **384-dimensional multilingual Sentence Transformers**, and **FAISS** (**1,434 indexed chunks**) integrated with **Groq API**, achieving **10/10 Hit@5** and **0.85 MRR** on a **10-query** English/Hindi retrieval evaluation set.
- Implemented typed Groq failure/rate-limit handling with bounded retry, interactive FAQ prompts, custom branding with Light/Dark theming across desktop/mobile viewports, **29 automated Pytest tests**, and Docker/Render deployment configs.

---

## Option B: Compact 3-Bullet Resume Version

**SchemeSaathi** | *Python, FastAPI, Streamlit, LangChain, Groq API, FAISS, SQLite*

- Built an end-to-end **FastAPI** + **Streamlit** platform (**9 REST endpoints**) covering **19 verified Central and Rajasthan schemes** (**33 official PDFs** in **SQLite**), featuring a Discovery-First deterministic `ALL`/`ANY` **eligibility engine** with targeted follow-up questions.
- Implemented a **PyMuPDF**, **LangChain (`langchain-groq`)**, **multilingual MiniLM (384-d)**, and **FAISS** RAG pipeline (**1,434 chunks**) with **Groq API** generation, page-level PDF citations, and typed error fallbacks, reaching **10/10 Hit@5** and **0.85 MRR** on a **10-query** retrieval benchmark.
- Built a responsive Light/Dark UI with FAQ prompt chips and scheme comparisons, verified by **29 Pytest unit, API, discovery, and headless UI tests** and containerized via **Docker** and **Render**.
