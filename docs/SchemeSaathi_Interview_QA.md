# SchemeSaathi — Complete Technical Interview Questions & Answers

**Candidate:** Mehul Dangda (B.Tech IT Undergrad · SKIT Jaipur)  
**Project:** SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant  
**Repository:** https://github.com/mehuldangda/SchemeSaathi  

---

## Group 1 — Project Overview

### Q1.1: Explain SchemeSaathi in 30–45 seconds.
- **Simple Conceptual Explanation:** SchemeSaathi is a CivicTech web app that matches users to Central and Rajasthan government schemes using exact rules, and answers follow-up questions strictly from official government PDFs.
- **Project-Specific Answer:** Built with a **Streamlit** frontend and **FastAPI** backend, it manages **19 verified active schemes** (**16 Central**, **3 Rajasthan**) backed by **33 official PDFs** stored in **SQLite** and **1,434 page-preserved chunks** indexed in **FAISS**. Eligibility checks run deterministically in Python (`PASS` / `FAIL` / `UNKNOWN`), while **Ask SchemeSaathi** uses **384-d multilingual Sentence Transformers**, **LangChain**, and **Gemini API** to produce cited bilingual answers.
- **Concise Interview-Ready Answer:** *"SchemeSaathi is a full-stack CivicTech platform I built with FastAPI and Streamlit to help citizens discover Central and Rajasthan schemes accurately. Its key design is separating eligibility checking from generative AI: a pure-Python deterministic rule engine checks structured SQLite rules with PASS/FAIL/UNKNOWN breakdowns, while a bilingual English-Hindi RAG pipeline searches 1,434 chunks across 33 official PDFs in FAISS and uses Gemini to explain benefits and rules with exact page citations."*
- **Follow-up:** *"How is this better than just wrapping Gemini?"* -> Explain that standard LLMs guess thresholds and leak stale data; SchemeSaathi enforces deterministic checks + verified official PDFs.

### Q1.2: What problem does it solve and why did you choose it?
- **Simple Conceptual Explanation:** Citizens face scattered government portals and confusing PDF circulars, while generic chatbots invent wrong rules.
- **Project-Specific Answer:** Portals like `scholarships.gov.in`, `hte.rajasthan.gov.in`, and `sje.rajasthan.gov.in` host dozens of lengthy PDFs with subtle rules (different parental income caps like ₹2.5L vs. ₹4.5L vs. ₹8L, or course-level exclusions). Students waste applications or miss eligible aid. I chose it to apply software engineering, REST APIs, database modeling, NLP embeddings, vector search, and RAG safety to a tangible Indian public-sector problem.
- **Concise Interview-Ready Answer:** *"Scholarship rules are spread across multiple portals in multi-page circulars, and generic AI chatbots often hallucinate outdated limits. I wanted to build an end-to-end engineering system combining deterministic business logic with trustworthy, cited RAG rather than building a trivial wrapper."*
- **Follow-up:** *"What was your individual contribution?"* -> Everything end-to-end: official circular audit, SQLite rule modeling, PyMuPDF + FAISS pipeline, deterministic engine, FastAPI REST API, Streamlit responsive UI redesign, 22 Pytest tests, retrieval benchmark, and Docker/Render configs.

### Q1.3: Explain the overall architecture and your biggest technical challenge.
- **Simple Conceptual Explanation:** A decoupled client-server architecture: Streamlit handles UI, FastAPI coordinates SQLite rules and FAISS+Gemini AI.
- **Project-Specific Answer:** Streamlit (`:8501`) communicates exclusively via JSON HTTP calls (`SchemeSaathiClient` in `app/frontend/api_client.py`) to FastAPI (`:8000`). FastAPI routes call `SchemeService` / `EligibilityEngine` (over `data/processed/schemesaathi.db`) or `RetrievalService` / `RAGService` (`index.faiss` + `chunks_metadata.json` + Gemini). **Biggest technical challenge:** Auditing Rajasthan SJE circulars revealed several official PDFs were **image-only scans** returning zero characters via PyMuPDF. Solving that honestly—excluding/archiving 3 unreadable schemes in `excluded_schemes_audit.json`, upgrading schemes only where text-extractable official circulars existed, and removing unused HTML scraping—kept data integrity intact without fragile OCR hacks.
- **Concise Interview-Ready Answer:** *"Streamlit calls a 7-endpoint FastAPI backend over REST. Inside FastAPI, structured eligibility runs against SQLite with zero LLM code, while Q&A runs through multilingual MiniLM embeddings, FAISS `IndexFlatIP`, LangChain, and Gemini. My biggest challenge was data integrity: I discovered several Rajasthan SJE circulars were non-searchable scanned images. Instead of scraping unverified blogs or guessing rules, I implemented empty-page diagnostics in PyMuPDF, excluded incomplete schemes in an audit manifest, and kept only 19 fully verifiable PDF-backed schemes."*
- **Follow-up:** *"How did you verify that PDFs weren't silently empty?"* -> `extract_pdf_pages()` logs `empty_or_scanned_pages` when cleaned text `< 20` chars.

---

## Group 2 — Python & Backend Engineering

### Q2.1: Why FastAPI instead of Flask or Django?
- **Simple Conceptual Explanation:** FastAPI gives automatic request validation, JSON serialization, and live interactive API docs right out of the box using Python type hints.
- **Project-Specific Answer:** In `app/backend/api/routes.py`, every endpoint (`POST /eligibility/evaluate`, `POST /chat/ask`, `POST /schemes/compare`) automatically validates complex nested inputs like `UserProfile` and `ChatAskRequest` via **Pydantic v2** and publishes OpenAPI `/docs` compatible with our `SchemeSaathi.postman_collection.json`. Flask would require third-party extensions for validation/Swagger, and Django is overkill when using SQLite + custom services without Django ORM/templates.
- **Concise Interview-Ready Answer:** *"I chose FastAPI over Flask because Pydantic validation and Swagger `/docs` are built directly into route signatures, which caught invalid profile values automatically with HTTP 422 errors and saved significant boilerplate. Compared to Django, FastAPI stays lightweight because we don't need Django's monolith ORM or templating."*
- **Follow-up:** *"GET vs. POST in your API?"* -> `GET` (`/health`, `/schemes`, `/schemes/{id}`, `/retrieval/search`) is idempotent reads via query/path params; `POST` (`/eligibility/evaluate`, `/chat/ask`, `/schemes/compare`) sends structured JSON payloads (`UserProfile`, conversation history, scheme lists) cleanly in request bodies.

### Q2.2: What is Pydantic and how does request validation prevent bugs in SchemeSaathi?
- **Simple Conceptual Explanation:** Pydantic parses raw incoming JSON into typed Python objects, checking ranges, allowed values, and custom normalization rules before your logic runs.
- **Project-Specific Answer:** `UserProfile` (`app/backend/schemas/profile.py`) enforces `age` (`0..100`), `annual_family_income` (`>= 0`), `previous_exam_percentage` (`0..100`), converts UI placeholders like `"Prefer not to say"` or `"Not specified"` to `None` (`field_validator`), and runs `sync_student_status` (`model_validator`) so `is_student=True` consistently implies `education_status="Enrolled / Studying"`. `SchemeDetail` also validates nested `LeafRule`/`RuleGroup` rule trees during SQLite seeding.
- **Concise Interview-Ready Answer:** *"Pydantic enforces schema contracts at both API boundaries and manifest seeding. For example, our `UserProfile` model normalizes 'Prefer not to say' strings to `None` and synchronizes `is_student` with `education_status`, ensuring missing fields are reliably treated as `UNKNOWN` rather than crashing or matching inaccurately."*
- **Follow-up:** *"How is error handling implemented?"* -> FastAPI raises structured `HTTPException` (e.g., `404` missing scheme, `503` unbuilt FAISS index), and `SchemeSaathiClient` translates connection/HTTP errors into clean Streamlit alerts.

### Q2.3: How do Frontend and Backend communicate?
- **Simple Conceptual Explanation:** Through HTTP JSON REST calls over a configurable URL (`BACKEND_URL`), keeping UI code strictly separate from AI and database logic.
- **Project-Specific Answer:** `app/frontend/api_client.py` defines `SchemeSaathiClient` using `httpx.Client` (`timeout=45.0`). `BACKEND_URL` resolves dynamically from environment variables or Streamlit `st.secrets` (never hardcoded to localhost in production), allowing independent deployment on Streamlit Cloud + Hugging Face Spaces or Docker Compose (`http://backend:8000`).
- **Concise Interview-Ready Answer:** *"Streamlit never imports SQLite, FAISS, or Gemini. All calls pass through `SchemeSaathiClient` over HTTP using `httpx` and a configurable `BACKEND_URL` environment variable or Streamlit Secret, which makes headless testing, Postman verification, and split cloud deployment straightforward."*

---

## Group 3 — RAG & Generative AI

### Q3.1: What is RAG and why not use a standalone Gemini chatbot?
- **Simple Conceptual Explanation:** RAG fetches relevant paragraphs from trusted documents first and instructs the AI to answer solely from those paragraphs.
- **Project-Specific Answer:** Indian scholarship guidelines specify exact amounts and dates (e.g., CSSS FY 2022–23 rates: ₹12,000/yr UG first 3 yrs, ₹20,000/yr PG / 4th-yr B.Tech; parental limit ₹4.5 lakh). A standalone Gemini prompt relies on static weights, mixes schemes up, and cannot cite specific downloaded circular pages. RAG binds Gemini to `<RETRIEVED_CONTEXT>` from **1,434 chunks across 33 official PDFs** with exact page numbers.
- **Concise Interview-Ready Answer:** *"A plain Gemini chatbot relies on parametric memory, which blurs similar schemes or uses outdated income limits. With RAG, we retrieve exact verified paragraphs from official PDFs at runtime and constrain Gemini to explain only what those passages support, complete with real PDF names and page citations."*

### Q3.2: Explain Chunking, Overlap, Embeddings, and Semantic Search in SchemeSaathi.
- **Simple Conceptual Explanation:** Chunking splits long PDFs into digestible paragraphs with slight overlap so sentences aren't sliced in half; embeddings convert text into meaning-preserving vectors so search matches concepts, not just exact keywords.
- **Project-Specific Answer:** `chunk_segments()` (`app/ingestion/chunking.py`) runs LangChain's `RecursiveCharacterTextSplitter` with `chunk_size=800` and `chunk_overlap=150` **within each page independently** so `page_number` never blurs across pages. `EmbeddingModel` (`app/ingestion/embeddings.py`) uses `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` to produce **384-dimensional L2-normalized vectors** enabling bilingual English/Hindi semantic retrieval.
- **Concise Interview-Ready Answer:** *"We split each PDF page separately using LangChain (`800` characters with `150` overlap) so context isn't cut at sentence boundaries while `page_number` metadata stays exact. Then `paraphrase-multilingual-MiniLM-L12-v2` encodes chunks and queries into normalized 384-d vectors, allowing Hindi and English questions to match relevant English PDF sections semantically."*
- **Follow-up:** *"Why 800/150 specifically?"* -> Small enough to retrieve focused rules without flooding LLM tokens, yet large enough to retain full bulleted conditions + overlap context.

### Q3.3: How does FAISS work, and how are citations and hallucinations controlled?
- **Simple Conceptual Explanation:** FAISS finds the closest chunk vectors mathematically (`Top-K`); Python builds clickable citations directly from retrieved metadata; and strict score thresholds + prompt rules stop the LLM from guessing.
- **Project-Specific Answer:** Because vectors are unit-normalized, `faiss.IndexFlatIP(384)` computes exact **cosine similarity**. `RetrievalService.search()` returns top-K chunks (`top_k=5` default, `min_score=0.15`), and `RAGService.ask()` rejects queries below `MIN_EVIDENCE_SCORE=0.25` before even calling Gemini (`insufficient_evidence`). Inside `app/prompts/rag_prompts.py`, retrieved text is sandboxed inside `<RETRIEVED_CONTEXT>` as untrusted data (prompt-injection defense). `_build_citations()` builds `Citation` objects deterministically in Python from chunk metadata—Gemini never generates URLs or page numbers.
- **Concise Interview-Ready Answer:** *"We store L2-normalized 384-d embeddings in FAISS `IndexFlatIP`, where inner product equals exact cosine similarity. Before calling Gemini, we enforce a `0.25` similarity floor, tag retrieved chunks inside `<RETRIEVED_CONTEXT>` with prompt-injection defenses, and construct `Citation` objects deterministically from chunk metadata in Python so page numbers and official PDF URLs can never be hallucinated."*
- **Follow-up:** *"Limitations of RAG here?"* -> Dense-only FAISS can miss exact circular reference numbers (solvable via BM25 hybrid search), and scanned PDFs without embedded text yield zero chunks without OCR.

---

## Group 4 — Database & Official Data Curation

### Q4.1: Why use BOTH SQLite and FAISS instead of just one?
- **Simple Conceptual Explanation:** SQLite handles exact structured data (rules, income numbers, filters), while FAISS handles fuzzy unstructured text search (PDF paragraphs).
- **Project-Specific Answer:** Checking `"State == Rajasthan AND Category == OBC AND Income <= 250000"` requires exact relational/JSON logic—semantic vectors are awful at exact `<=` inequalities! Meanwhile, searching `"how is scholarship paid in technical 4th year?"` across 33 PDFs requires dense semantic matching in FAISS (`1,434` chunks + `chunks_metadata.json`). Keeping both separate (`136 KB` SQLite + `3.9 MB` vector store) keeps each tool doing what it's best at.
- **Concise Interview-Ready Answer:** *"SQLite stores exact structured scheme metadata and JSON eligibility rules that require strict relational filtering and numeric comparisons, whereas FAISS stores 384-d dense embeddings for semantic retrieval over unstructured PDF text. Using both gives us exact rule determinism plus natural-language Q&A."*

### Q4.2: How were documents verified, why remove BeautifulSoup, and what happened to scanned PDFs?
- **Simple Conceptual Explanation:** We verified every circular against official portals, removed unreadable scanned PDFs cleanly, and dropped HTML scraping once all retained schemes had official PDFs.
- **Project-Specific Answer:** Every active scheme's rules come from official PDFs on `scholarships.gov.in`, `hte.rajasthan.gov.in`, or `sje.rajasthan.gov.in`. PyMuPDF revealed 3 Rajasthan schemes (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 NMMSS FAQ relied on image-only scans (0 extractable text), so they were excluded/archived in `data/archived_documents/` and logged in `data/metadata/excluded_schemes_audit.json`. Auditing showed 100% of remaining 19 verified schemes are backed by 33 text-extractable PDFs, so `html_extractor.py`, `beautifulsoup4`, and `lxml` were removed.
- **Concise Interview-Ready Answer:** *"We strictly sourced official PDFs rather than blogs. When PyMuPDF detected 0-character image scans on three Rajasthan circulars, we archived and documented them as excluded rather than inventing rules or adding fragile OCR. Because all 19 retained active schemes are backed by 33 clean PDFs with exact page numbers, I removed BeautifulSoup HTML extraction to simplify dependencies and improve citation precision."*

---

## Group 5 — Eligibility Engine

### Q5.1: How does the deterministic engine evaluate nested rules and missing data?
- **Simple Conceptual Explanation:** It recursively walks rule trees (`ALL` = AND, `ANY` = OR) using 9 safe comparison operators, marking unanswered inputs `UNKNOWN` instead of passing them.
- **Project-Specific Answer:** `eligibility_engine.py` evaluates `LeafRule` (via 9 safe operators—never `eval()`) and recursive `RuleGroup` nodes. If `verified=False` or `user_val is None`, `_evaluate_leaf` emits `UNKNOWN`. `RuleGroup(ALL)` fails if any child fails, passes only if all pass; `RuleGroup(ANY)` passes if any child passes (e.g., `central-free-coaching-sc-obc-pmcares` passes either SC/OBC `<= ₹8L` OR `is_pm_cares_child=True`). Outcome priority: verified with zero failures/unknowns -> `Eligible based on available criteria`; zero failures + some unknowns -> `Potentially eligible / More information needed`; any failure -> `Not eligible`; unverified/empty/no data -> `Unable to determine`.
- **Concise Interview-Ready Answer:** *"The engine walks Pydantic `LeafRule` and nested `ALL`/`ANY` `RuleGroup` trees using nine explicit comparison functions without `eval()`. Any blank field or unverified rule returns `UNKNOWN`, never `PASS`. Every evaluated condition returns the user's input, the threshold, `PASS`/`FAIL`/`UNKNOWN`, a plain-English reason, and the official PDF page reference."*

---

## Group 6 — NLP & Retrieval Evaluation Metrics

### Q6.1: Explain 384-d embeddings, Cosine/Inner-Product Similarity, Hit@5, and MRR.
- **Simple Conceptual Explanation:** An embedding turns meaning into a 384-number coordinate; cosine similarity measures vector alignment (`0` to `1`); Hit@5 checks whether a good source landed in the top 5; MRR rewards ranking the right source at #1 vs #4.
- **Project-Specific Answer:** Using `scripts/evaluate_retrieval.py` on `tests/eval_dataset.json` (10 English/Hindi queries, `top_k=5`): **Hit@5 = 10/10 (1.0)** and **MRR = 0.85** (8 queries hit at rank 1 = `1.0`, 2 hit at rank 4 = `0.25`, average `(8 + 0.5)/10 = 0.85`). Importantly, 100% Hit@5 reflects **document retrieval on those 10 queries—never "100% chatbot accuracy"**.
- **Concise Interview-Ready Answer:** *"Because MiniLM normalizes vectors to length 1, FAISS `IndexFlatIP` inner product computes exact cosine similarity across 384 semantic dimensions. On our 10-query bilingual benchmark, Hit@5 is 10/10 (`1.0`) and MRR is `0.85`. That specifically validates that FAISS surfaces the right scheme PDF in the top 5 results—it is not a claim of 100% end-to-end LLM answer accuracy."*

---

## Group 7 — Testing, Security & Deployment

### Q7.1: What did you test, why mock Gemini, and how are API keys protected?
- **Simple Conceptual Explanation:** We wrote automated unit, integration, and UI smoke tests in Pytest, mocking Gemini calls so tests run fast and free without wasting API quota, while keeping keys strictly on the backend.
- **Project-Specific Answer:** `pytest -v tests/` runs **22 tests** (`22 passed in 13.03s`) covering boundary income values (`449,999` / `450,000` / `450,001`), missing `None` rules, `ALL`/`ANY` logic, PyMuPDF page/scan checks, FAISS save/load/filtering, all 7 FastAPI endpoints, mocked Gemini/429 quota error fallbacks, and headless Streamlit `AppTest` across all 4 tabs. `GEMINI_API_KEY` stays strictly in `.env` (gitignored & `.dockerignore`d) inside FastAPI—never passed to Streamlit or logged, and user profiles remain session-only (`st.session_state`).
- **Concise Interview-Ready Answer:** *"We run 22 Pytest tests across eligibility boundaries, PDF page extraction, FAISS retrieval, all 7 REST routes, mocked Gemini quota failures, and headless Streamlit UI rendering. Mocking Gemini keeps CI deterministic and avoids burning API quota. On deployment, `GEMINI_API_KEY` stays backend-only in `.env` or server secrets, never exposed to the browser or committed to Git."*

---

## Group 8 — Difficult Follow-Up & Scenario Questions

### Q8.1: What would break if SchemeSaathi scaled to 100,000 concurrent users?
- **Conceptual Explanation:** Single-file SQLite locks on heavy concurrent writes and in-process FAISS/PyTorch RAM limit horizontal scaling.
- **Project-Specific Answer:** Currently our DB is read-only metadata, so reads scale well until CPU-bound `EmbeddingModel.embed_query()` saturates single-worker Uvicorn threads. At scale, I would move SQLite to Postgres (if saving analytics/feedback), pre-warm multiple stateless FastAPI replicas behind a load balancer or external Qdrant/pgvector store, cache frequent query embeddings in Redis, and serve quantized ONNX MiniLM embeddings.
- **Concise Interview-Ready Answer:** *"Our read-only SQLite metadata wouldn't bottleneck first—CPU-bound sentence embedding inside a single Uvicorn process would. To scale, I'd switch embeddings to ONNX Runtime across multi-worker FastAPI containers behind a load balancer, add query caching, and move FAISS metadata into a dedicated vector DB like Qdrant if the corpus grew past tens of thousands of documents."*

### Q8.2: What happens if FAISS retrieves irrelevant chunks, or two documents contradict each other?
- **Answer:** First, `RetrievalService` enforces `min_score=0.15` and `RAGService` enforces `MIN_EVIDENCE_SCORE=0.25`—completely unrelated questions never even reach Gemini (`insufficient_evidence`). Second, if two official documents exist (e.g., an updated circular vs. older guidelines), we preserve `document_date` in chunk metadata and `schemes_manifest.json`, explicitly instruct Gemini to distinguish dates/versions and prioritize newer revisions, and surface both citations transparently.

### Q8.3: How do you handle multilingual queries and unverified/incorrect user inputs?
- **Answer:** Multilingual retrieval relies on `paraphrase-multilingual-MiniLM-L12-v2` (mapping Hindi & English into the same 384-d space) plus `rag_prompts.py` instructing Gemini to answer in Hindi when asked in Hindi. For eligibility: Pydantic validates numeric ranges (`age 0..100`, non-negative income), unverified rules always yield `UNKNOWN`, and all UI results display clear preliminary-assessment disclaimers directing final confirmation to official portals.
