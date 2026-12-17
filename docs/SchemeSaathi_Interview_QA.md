# SchemeSaathi — Complete Technical Interview Questions & Answers

**Candidate:** Mehul Dangda (B.Tech IT Undergrad · SKIT Jaipur)  
**Project:** SchemeSaathi — AI-Powered Government Scheme Discovery & Eligibility Assistant  
**Repository:** https://github.com/mehuldangda/SchemeSaathi  

---

## Group 1 — Project Overview & Architecture

### Q1.1: Explain SchemeSaathi and what problem it solves.
- **Conceptual Explanation:** A decoupled CivicTech web app pairing exact rule evaluation with PDF-grounded AI explanations so citizens don't rely on chatbot guesses.
- **Project-Specific Answer:** Users start with minimal inputs (**State of residence** + 4 optional fields) in Streamlit (`:8501`), triggering our FastAPI backend (`:8000`) to classify **19 active schemes** (**16 Central**, **3 Rajasthan**) stored in SQLite (`136 KB`). Selecting a scheme runs targeted follow-up questions (`FIELD_REGISTRY`), while **Ask SchemeSaathi** retrieves from **1,434 chunks across 33 official PDFs** in FAISS and generates answers via **Groq (`ChatGroq`)** with page citations.
- **Concise Interview Answer:** *"SchemeSaathi separates eligibility calculation from generative AI: a Discovery-First pure-Python rule engine classifies schemes with PASS/FAIL/UNKNOWN breakdowns, while a bilingual RAG pipeline searches 1,434 official PDF chunks in FAISS and calls Groq strictly to explain retrieved facts with real page citations."*
- **Follow-up:** *"What is your single biggest architectural rule?"* -> The LLM never approves or rejects an applicant.

### Q1.2: Why keep Streamlit and FastAPI separated instead of building a Streamlit-only app?
- **Conceptual Explanation:** Separating UI from backend API services keeps ML models, database connections, and API secrets off the frontend process.
- **Project-Specific Answer:** PyTorch + `paraphrase-multilingual-MiniLM-L12-v2` (~700–900 MB RSS), FAISS, SQLite, and `GROQ_API_KEY` stay encapsulated behind **9 REST endpoints** in FastAPI. Streamlit calls `SchemeSaathiClient` over `BACKEND_URL` via `httpx`, letting Postman, `pytest TestClient`, and split hosting (Streamlit Community Cloud + HF Spaces) reuse the exact same API.
- **Concise Interview Answer:** *"Decoupling prevents Streamlit UI reruns from reloading PyTorch/FAISS, keeps `GROQ_API_KEY` strictly on the backend, and gives us clean testable REST APIs usable by Postman or any frontend client."*

---

## Group 2 — Groq API Integration (vs. Gemini)

### Q2.1: Why did you choose Groq over Gemini?
- **Conceptual Explanation:** Groq provides fast LLM chat inference over LPU hardware with predictable HTTP errors, active production open-weight models, and clean OpenAI-compatible SDK handling.
- **Project-Specific Answer:** We migrated from `langchain-google-genai` to `langchain-groq` (`ChatGroq`) configured via `GROQ_API_KEY` and `GROQ_MODEL=openai/gpt-oss-120b`. Following Groq's August 2026 deprecation of `llama-3.3-70b-versatile`, `openai/gpt-oss-120b` offers an active production 131K-context MoE model with strong English/Hindi RAG grounding and ~500 tokens/sec throughput, eliminating Gemini model-version deprecation issues and improving response speed.
- **Concise Interview Answer:** *"I migrated to Groq via `ChatGroq` (`openai/gpt-oss-120b`) for lower latency, a 131K context window, predictable rate-limit headers, and active production model stability compared to previous Gemini deprecations—while keeping the provider model swappable via `.env`."*
- **Follow-up:** *"Could you switch Groq models without touching code?"* -> Yes, update `GROQ_MODEL` in `.env` cleanly.

### Q2.2: How is Groq integrated with LangChain, and does Groq generate the embeddings?
- **Conceptual Explanation:** Groq is integrated via `ChatGroq` inside LangChain Expression Language (`prompt | llm | StrOutputParser()`), while embeddings are generated locally by Sentence Transformers—NOT Groq.
- **Project-Specific Answer:** In `app/backend/services/rag_service.py`, `RAGService` caches a `ChatGroq(model=settings.groq_model, api_key=..., temperature=0.1, max_tokens=1024, timeout=20.0, max_retries=0)` instance per `(api_key, model_name)`. Meanwhile, `EmbeddingModel` (`app/ingestion/embeddings.py`) uses **`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`** locally to create 384-d vectors for FAISS.
- **Concise Interview Answer:** *"No—Groq only handles chat generation inside our `prompt | ChatGroq | StrOutputParser()` LangChain chain. Sentence embeddings stay local with 384-d multilingual MiniLM so Hindi and English search in FAISS works offline with zero embedding API cost."*

### Q2.3: What happens if Groq API is unavailable, times out, hits 429, or lacks a key?
- **Conceptual Explanation:** Failures are typed cleanly, retried safely only when transient, never mislabeled as backend crashes, and always return retrieved PDF evidence.
- **Project-Specific Answer:** Setting `max_retries=0` on `ChatGroq` avoids nested retry loops; `RAGService._invoke_with_bounded_retry()` retries only transient `429`/`5xx`/timeouts up to 2 times (`<= 3s` backoff respecting `Retry-After`) while immediately surfacing `401/403` (`groq_auth_error`), `404` (`groq_model_not_found`), `400`, or `413` (`llm_used=False`, keeping all `citations` and `retrieved_chunks`). On the frontend, `SchemeSaathiClient` separates `ConnectError` vs. `TimeoutException` (`35s` read timeout) vs. HTTP status so upstream Groq failures never falsely claim the FastAPI server is offline.
- **Concise Interview Answer:** *"When Groq is unconfigured, rate-limited, or errors out, we return typed status codes (`groq_not_configured`, `groq_rate_limit`, `groq_auth_error`, `groq_timeout`) with `llm_used=False` while keeping all retrieved PDF excerpts and citations intact—and `httpx` cleanly separates backend connect errors from LLM timeouts."*

---

## Group 3 — Discovery-First & Deterministic Eligibility

### Q3.1: What is the difference between Discovery and final Eligibility, and why does `UNKNOWN` not mean `FAIL`?
- **Conceptual Explanation:** Discovery finds potentially relevant schemes using minimal demographics without penalizing blank optional fields; final Eligibility verifies scheme-specific rules and institutional notes.
- **Project-Specific Answer:** In Stage 1 (`POST /eligibility/discover`), entering just `state="Rajasthan"` shows all 19 applicable schemes under *May Apply — More Details Needed* rather than rejecting users on omitted income or gender (`UNKNOWN` never equals `FAIL`, and blank income never defaults to `0`). Selecting a scheme (`POST /eligibility/check/{id}`) evaluates remaining rules cleanly, reserving *Unable to Assess* strictly for unverified/incomplete official source rules (`verification_status == "unverified"`).
- **Concise Interview Answer:** *"Discovery acts as a non-penalizing filter on minimal inputs where missing details stay `UNKNOWN` under `May Apply`, whereas `Not Eligible` requires a verified mandatory rule to explicitly `FAIL`. Final Eligibility still notes institutional checks (like AICTE college approval) that software cannot auto-verify."*

### Q3.2: How does the system handle nested `ANY`/`ALL` rules, and how are scheme-specific questions generated?
- **Conceptual Explanation:** Recursive three-valued logic evaluates `ALL` (AND) and `ANY` (OR) nodes without `eval()`, and our walker only generates questions for `UNKNOWN` branches that can still alter the outcome.
- **Project-Specific Answer:** In `discovery_service.py`, `collect_unresolved_fields()` inspects each node: if a node evaluates to `PASS` or `FAIL`, it stops recursing there. For example, in `central-free-coaching-sc-obc-pmcares`, if a candidate selects `ST`, the `SC/OBC + income` `ALL` branch fails, leaving the `ANY` group `UNKNOWN` solely on `is_orphan_or_single_parent_child`—so `FIELD_REGISTRY` asks the orphan/PM CARES question without asking irrelevant `annual_family_income`! Conversely, in `central-aicte-pragati-degree`, choosing `Male` immediately marks the scheme *Not Eligible*, whereas `Female` asks only `education_level`.
- **Concise Interview Answer:** *"We walk nested `ALL`/`ANY` trees recursively with three-valued logic and skip already-resolved or failed branches, mapping only remaining `UNKNOWN` keys through `FIELD_REGISTRY` into one compact follow-up form."*

---

## Group 4 — RAG, Citations, Hallucinations & Evaluation

### Q4.1: How do you prevent unsupported answers, verify citations, and handle conflicting official circulars?
- **Conceptual Explanation:** Strict retrieval similarity thresholds, prompt-injection delimiters, Python-built citations, and document date tracking keep answers grounded.
- **Project-Specific Answer:** First, if FAISS top score `< MIN_EVIDENCE_SCORE (0.25)`, `RAGService` stops with `insufficient_evidence` without calling Groq. Second, `rag_prompts.py` places chunks inside `<RETRIEVED_CONTEXT>` marked as untrusted data and forbids inventing thresholds. Third, `_build_citations()` constructs `[Source N]` objects in Python directly from chunk metadata (`source_document`, `page_number` 1-based via PyMuPDF, `official_source_url`), preventing fabricated URLs or page numbers. For conflicting circulars, every chunk preserves `document_date` and verified rules capture current revisions (while un-OCRed scanned circulars are excluded in `excluded_schemes_audit.json`).
- **Concise Interview Answer:** *"We prevent hallucinations with a `0.25` similarity threshold, `<RETRIEVED_CONTEXT>` prompt-injection guards, deterministic metadata-built citations in Python, and explicit exclusion of unreadable scanned PDFs."*

### Q4.2: How do FAQ chips work, how do you evaluate RAG, and why is 10/10 Hit@5 NOT 100% chatbot accuracy?
- **Conceptual Explanation:** FAQ chips trigger live RAG API requests (never prewritten answers), and Hit@5 measures whether FAISS retrieves a relevant source chunk—not whether the LLM summarizes perfectly across all possible queries.
- **Project-Specific Answer:** Clicking any of the 10 active-corpus FAQ chips in `ask_assistant.py` submits a genuine `POST /chat/ask` request running FAISS + `ChatGroq` + real citations. On `tests/eval_dataset.json` (10 queries: 9 English, 1 Hindi, `top_k=5`), `evaluate_retrieval.py` measures **`10/10` Hit@5 (`1.0`)** and **`MRR = 0.85`**. That proves retrieval quality on our 10-query benchmark set—NOT end-to-end LLM correctness or generalization across arbitrary unseen questions.
- **Concise Interview Answer:** *"FAQ chips run the real FAISS + Groq RAG pipeline with zero canned replies. Our 10-query retrieval benchmark measures `10/10` Hit@5 and `0.85` MRR, which confirms FAISS ranks relevant PDFs in top-5—not that the LLM is 100% error-free."*

---

## Group 5 — Database, Pytest, Security & Scaling

### Q5.1: Why keep both SQLite and FAISS, how is security enforced, and how would you scale this app?
- **Conceptual Explanation:** SQLite enforces structured relational queries while FAISS handles semantic vector similarity; keeping secrets backend-only and scaling CPU embedding workers cleanly prepare it for higher traffic.
- **Project-Specific Answer:** Checking `income <= 250000` requires SQLite + Python comparisons, while searching PDF paragraphs requires FAISS. `GROQ_API_KEY` stays backend-only in `.env`/secrets (excluded from Git/Docker), profiles remain session-only in `st.session_state`, and **29 Pytest tests** verify rule trees, discovery regressions, PyMuPDF scans, all 7 Groq error classes, 9 REST endpoints, and Light/Dark headless UI rendering. At high scale (100k+ users), I would convert `MiniLM` to ONNX Runtime across multi-worker stateless FastAPI replicas, cache frequent query embeddings in Redis, and swap in Qdrant + Postgres if data/user concurrency required persistent state.
- **Concise Interview Answer:** *"SQLite handles exact structured eligibility rules while FAISS handles semantic PDF search. Secrets stay backend-only (`GROQ_API_KEY` never enters Streamlit), 29 automated tests guard regressions, and scaling would focus on stateless ONNX embedding workers, Redis query caching, and externalizing FAISS into Qdrant."*
