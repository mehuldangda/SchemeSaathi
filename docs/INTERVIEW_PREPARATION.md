# SchemeSaathi Technical Interview Preparation

Project-specific interview questions and answers grounded in the actual SchemeSaathi codebase.

---

### 1. Explain SchemeSaathi in 30 seconds.
**Simple concept:** A hybrid GovTech assistant that helps citizens and students discover government schemes without AI hallucinations.  
**Project-specific answer:** "SchemeSaathi is a full-stack Python application built with FastAPI, SQLite, FAISS, Sentence Transformers, LangChain, Gemini, and Streamlit. It combines two separate systems: a deterministic rule-based eligibility engine that evaluates a non-PII user profile against verified Central and Rajasthan scheme rules (`PASS`/`FAIL`/`UNKNOWN`), and a document-grounded RAG assistant ('Ask SchemeSaathi') that retrieves passages from downloaded official PDFs and cites exact documents and page numbers."

---

### 2. Explain its complete architecture.
**Simple concept:** Frontend -> Backend API -> Dual Engines (Rules + RAG) -> SQLite & FAISS.  
**Project-specific answer:** "Streamlit (`app/frontend/streamlit_app.py`) handles only presentation and session state, calling our FastAPI REST API (`app/backend/api/routes.py`) via `httpx`. On the backend, `/eligibility/evaluate` invokes `eligibility_engine.py` against structured rules stored in SQLite (`data/processed/schemesaathi.db`), while `/chat/ask` runs `retrieval_service.py` over a FAISS `IndexFlatIP` index (`data/vector_store/index.faiss`) paired with `chunks_metadata.json`, then passes the retrieved official chunks through a LangChain prompt to Gemini."

---

### 3. What is RAG and why did you choose it?
**Simple concept:** Retrieving relevant verified text at query time and giving it to an LLM as context.  
**Project-specific answer:** "Government schemes change income ceilings and deadlines across academic years—for example, NMMSS raised its income limit to Rs. 3.50 lakh and DEPwD revised its guidelines in September 2024. Relying on an LLM's pretraining memory risks outdated or fabricated answers. With RAG, every answer is grounded in official PDFs stored in `data/raw_documents/` and carries verifiable page-level citations."

---

### 4. What are embeddings and how does semantic search work?
**Simple concept:** Turning text into numeric vectors so similar meanings sit close together in vector space.  
**Project-specific answer:** "In `app/ingestion/embeddings.py`, we encode document chunks and user queries with `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` into L2-normalized 384-dimensional vectors. Because vectors are unit-normalized, inner product in FAISS `IndexFlatIP` equals cosine similarity—allowing both English and Hindi queries to match relevant scheme clauses semantically even when exact keywords differ."

---

### 5. What is FAISS and why keep metadata separately?
**Simple concept:** FAISS is a fast vector similarity index, not a full document database.  
**Project-specific answer:** "FAISS `IndexFlatIP` stores only float32 embedding vectors and returns integer indices and similarity scores. In `build_vector_index.py`, we store the corresponding text and provenance (`scheme_id`, `source_document`, `page_number`, `official_source_url`) in `chunks_metadata.json` aligned by index position, which also lets `RetrievalService.search` apply `scheme_id` and `government_level` filtering cleanly."

---

### 6. What is chunking and why is overlap used?
**Simple concept:** Splitting long documents into small retrievable pieces with slight overlap so context isn't cut in half.  
**Project-specific answer:** "Using LangChain's `RecursiveCharacterTextSplitter` in `app/ingestion/chunking.py`, we split text with `chunk_size=800` and `chunk_overlap=150`. Overlap ensures a rule sentence or income limit split near a boundary remains intact in at least one chunk, while keeping chunks focused enough to fit within our top-k LLM context."

---

### 7. How are PDF page numbers preserved?
**Simple concept:** Split each page separately instead of concatenating the whole PDF first.  
**Project-specific answer:** "In `pdf_extractor.py`, PyMuPDF extracts each page as a separate `ExtractedSegment(text, page_number, section)` with a 1-based `page_number`. `chunk_segments()` then runs `RecursiveCharacterTextSplitter` per segment rather than across the entire document, so a chunk never spans two pages and always carries its true page number. For HTML pages (`html_extractor.py`), `page_number` is kept `None` so we never invent page numbers."

---

### 8. What is the difference between FAISS and SQLite in this project?
**Simple concept:** SQLite stores structured, exact records; FAISS searches unstructured text by semantic meaning.  
**Project-specific answer:** "SQLite (`schemesaathi.db`) stores deterministic structured metadata—scheme names, departments, verification status, document checklists, and JSON eligibility rule trees—used for filtering, comparison, and exact rule evaluation. FAISS stores dense vector embeddings of raw official document chunks for semantic Q&A retrieval."

---

### 9. Why use FastAPI and how does Streamlit communicate with it?
**Simple concept:** FastAPI separates business logic into a validated REST service.  
**Project-specific answer:** "FastAPI gives us Pydantic v2 request/response validation, clean HTTP error codes (404/422), OpenAPI/Swagger docs for Postman testing, and independent testability via `TestClient`. Streamlit never accesses SQLite or FAISS directly; `app/frontend/api_client.py` calls FastAPI endpoints over HTTP (`BACKEND_URL`)."

---

### 10. How does the eligibility engine work, and why not use an LLM for eligibility?
**Simple concept:** Deterministic rule evaluation over structured operators (`<=`, `in`, `ALL`/`ANY`), never probabilistic AI guessing.  
**Project-specific answer:** "`app/backend/services/eligibility_engine.py` evaluates `LeafRule` and nested `RuleGroup` (`ALL`/`ANY`) nodes against `UserProfile` without `eval()` and without any LLM imports. Missing inputs (`None` / 'Prefer not to say') or unverified rules always evaluate to `UNKNOWN`, never `PASS`. Using an LLM for eligibility would risk inconsistent boundary comparisons (e.g., income = 4,50,000 vs 4,50,001) and non-auditable rejections."

---

### 11. How do you prevent hallucinations and handle irrelevant queries or missing citations?
**Simple concept:** Retrieval threshold gating + deterministic citation extraction + strict system prompt + honest fallbacks.  
**Project-specific answer:** "First, `RAGService.ask` checks `MIN_EVIDENCE_SCORE` (0.25); if no retrieved chunk meets the threshold, it returns `insufficient_evidence` without calling Gemini. Second, `Citation` objects are constructed purely in Python (`_build_citations`) from retrieved chunk metadata, never by the LLM. Third, our system prompt treats `<RETRIEVED_CONTEXT>` as untrusted reference data (preventing prompt injection) and instructs Gemini to say when something is not verified. Finally, if `GEMINI_API_KEY` is missing or quota fails, it returns retrieved official passages honestly."

---

### 12. What limitations does SchemeSaathi currently have?
**Project-specific answer:**
1. "Some Rajasthan SJE circular PDFs (such as 2021 Anuprati and Ambedkar DBT guidelines and the 2023 Palanhar order) are image-only scans without embedded text; PyMuPDF detects `0` extractable characters, so we honestly mark those rules `partially_verified` or `unverified` instead of guessing from unofficial blogs—adding OCR (e.g., Tesseract) would unlock them."
2. "Semantic retrieval currently uses dense vectors only; adding hybrid BM25 keyword search could improve exact numeric/code lookups."
3. "Eligibility rules rely on self-reported profile inputs (e.g., exam percentage as a proxy for CSSS's 80th board percentile) and do not verify institution lists (e.g., NIRF Top-50 or AISHE codes)."
