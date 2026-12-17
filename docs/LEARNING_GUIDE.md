# SchemeSaathi Learning Guide

A beginner-friendly guide to every technology used in SchemeSaathi, why it was chosen, where it lives in the codebase, and what alternatives exist.

| Technology | Role in SchemeSaathi | Where Used | Why Chosen | Alternatives |
|---|---|---|---|---|
| **Python 3.11** | Core language for backend, ingestion, tests, and UI | Entire repo | Rich ecosystem for AI/NLP, PDFs, and web APIs | Node.js, Go (weaker ML/NLP ecosystem) |
| **FastAPI** | REST API server with automatic OpenAPI/Swagger docs | `app/backend/main.py`, `routes.py` | Fast, async-ready, native Pydantic v2 validation | Flask, Django REST Framework |
| **Pydantic v2** | Strict request/response & rule-tree schema validation | `app/backend/schemas/*.py`, `config.py` | Prevents invalid inputs (e.g., negative income) early | Marshmallow, dataclasses |
| **Streamlit** | Multi-page interactive frontend | `app/frontend/streamlit_app.py`, `app_pages/` | Rapid, clean data/chat UI in pure Python | React + Next.js, Gradio |
| **SQLite** | Relational storage for verified schemes & source docs | `app/backend/database/`, `data/processed/schemesaathi.db` | Zero-server, single-file ACID DB ideal for ~20–500 schemes | PostgreSQL (needed for high concurrency) |
| **PyMuPDF (`pymupdf`)** | Page-by-page PDF text extraction | `app/ingestion/extractors/pdf_extractor.py` | Fast, accurate page numbers, detects scanned PDFs | `pypdf`, `pdfplumber` |
| **BeautifulSoup4** | Cleaning & extracting HTML portal pages | `app/ingestion/extractors/html_extractor.py` | Simple DOM traversal to remove nav/scripts | `trafilatura`, `lxml` directly |
| **LangChain** | Text splitting & prompt/chain orchestration | `chunking.py`, `rag_prompts.py`, `rag_service.py` | Clean `RecursiveCharacterTextSplitter` and `prompt \| llm` LCEL | LlamaIndex, custom Python wrappers |
| **Sentence Transformers** | Converts text chunks & queries into vectors | `app/ingestion/embeddings.py` | Local, free multilingual embeddings (`paraphrase-multilingual-MiniLM-L12-v2`) | OpenAI embeddings, Gemini embeddings |
| **FAISS** | Fast in-memory vector similarity search | `build_vector_index.py`, `retrieval_service.py` | Lightweight local similarity search with zero external DB server | Chroma, Qdrant, pgvector |
| **Google Gemini API** | Plain-language grounded answer generation | `app/backend/services/rag_service.py` | Strong English/Hindi synthesis & configurable model via `.env` | OpenAI GPT, local Ollama/Llama |
| **Pytest & HTTPX** | Unit, integration, API, and headless UI testing | `tests/*.py`, `app/frontend/api_client.py` | Fast deterministic verification including `TestClient` & `AppTest` | `unittest`, Postman Newman |
