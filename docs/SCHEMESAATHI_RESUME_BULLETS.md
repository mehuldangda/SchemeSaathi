# SchemeSaathi — ATS-Friendly Resume Content

## Project Header & Concise Description

**SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant** | *Python, FastAPI, Streamlit, Pydantic, LangChain, Gemini API, Sentence Transformers, FAISS, PyMuPDF, SQLite*

End-to-end hybrid CivicTech application combining a deterministic rule-based eligibility engine with a bilingual (English/Hindi) Retrieval-Augmented Generation (RAG) assistant grounded in verified Central and Rajasthan official PDF circulars.

**Tech Stack Line:** `Python, FastAPI, Streamlit, Pydantic, LangChain, Gemini API, Sentence Transformers, FAISS, PyMuPDF, SQLite, Pytest, Docker`

---

## Option A: Strong 4-Bullet Resume Version

**SchemeSaathi** | *Python, FastAPI, Streamlit, LangChain, FAISS, Gemini API, PyMuPDF, SQLite*

- Architected a decoupled **FastAPI** and **Streamlit** application exposing **7 REST API endpoints** across **19 verified Central and Rajasthan government schemes** backed by **33 official PDF documents** stored in **SQLite**.
- Engineered a deterministic, LLM-free **rule-based eligibility engine** supporting **9 comparison operators** and nested `ALL`/`ANY` logic with transparent `PASS`/`FAIL`/`UNKNOWN` breakdowns so missing inputs never falsely qualify applicants.
- Built a page-preserving RAG pipeline using **PyMuPDF**, **LangChain**, **384-dimensional multilingual Sentence Transformers**, and **FAISS** (**1,434 indexed chunks**), achieving **10/10 Hit@5** and **0.85 MRR** on a **10-query** bilingual evaluation set with exact PDF page citations via the **Gemini API**.
- Designed a progressive-disclosure frontend with inline document checklists and side-by-side scheme comparison, validated with **22 automated Pytest unit/integration/UI tests** and containerized via **Docker** and **Render**.

---

## Option B: Compact 3-Bullet Resume Version

**SchemeSaathi** | *Python, FastAPI, Streamlit, LangChain, FAISS, Gemini API, SQLite*

- Built an end-to-end **FastAPI** + **Streamlit** platform covering **19 verified Central and Rajasthan schemes** (**33 official PDFs** in **SQLite**), pairing a deterministic `ALL`/`ANY` **eligibility rule engine** (`PASS`/`FAIL`/`UNKNOWN` auditing) with a progressive-disclosure user profile workflow.
- Implemented a **PyMuPDF**, **LangChain**, **multilingual MiniLM (384-d)**, and **FAISS** RAG pipeline (**1,434 chunks**) with grounded **Gemini API** answers and page-level PDF citations, reaching **10/10 Hit@5** and **0.85 MRR** across a **10-query** English/Hindi retrieval benchmark.
- Exposed **7 Pydantic-validated REST endpoints**, authored a **22-test Pytest suite** covering rule boundaries, retrieval, mocked LLM fallbacks, and headless UI smoke tests, and packaged the stack with **Docker** deployment configs.
