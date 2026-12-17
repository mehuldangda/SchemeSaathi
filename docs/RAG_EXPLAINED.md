# RAG Pipeline & Groq Integration Explained

## 1. Why RAG + Groq?

Government scholarships enforce exact income thresholds, age caps, and course exclusions across specific PDF revisions. Asking an ungrounded LLM produces hallucinations or outdated numbers. SchemeSaathi pairs **FAISS semantic retrieval** over verified PDFs with **Groq (`ChatGroq`)** inference:
- **Embeddings stay local (`Sentence Transformers`):** Groq provides fast LLM chat completion, NOT sentence embeddings. Separating local multilingual embeddings (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d) from Groq generation keeps vector indexing deterministic, offline-capable, and free of per-token embedding charges.
- **Why Groq (`openai/gpt-oss-120b`)?** Replaces legacy Gemini integration via `langchain-groq` (`ChatGroq`). `openai/gpt-oss-120b` is Groq's active production flagship MoE model (following the August 2026 deprecation of `llama-3.3-70b-versatile` on Groq), offering a 131,072-token context window, strong English & Hindi instruction adherence, low latency, and configurability via `GROQ_MODEL`.

## 2. Complete Ingestion -> Retrieval -> Generation Pipeline

1. **PDF Extraction (`app/ingestion/extractors/pdf_extractor.py`):** PyMuPDF extracts text page-by-page (`page_number` 1-based), detecting empty/scanned pages rather than fabricating text.
2. **Text Cleaning (`app/ingestion/cleaner.py`):** NFKC normalization preserving Hindi Devanagari characters and `₹` symbols.
3. **Page-Preserving Chunking (`app/ingestion/chunking.py`):** LangChain `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) runs inside each page independently -> **1,434 chunks across 33 official PDFs** (`3,987.2 KB` total vector store).
4. **Multilingual Embeddings & FAISS (`app/ingestion/embeddings.py`, `app/backend/services/retrieval_service.py`):** Produces L2-normalized 384-d `float32` vectors stored in `faiss.IndexFlatIP` so inner product equals exact cosine similarity. Metadata filters (`scheme_id`, `government_level`) filter candidate pools fetched from `chunks_metadata.json`.
5. **Evidence Gate (`MIN_EVIDENCE_SCORE = 0.25`):** Queries without relevant retrieved passages return `llm_status="insufficient_evidence"` with official portal links—Groq is never called.
6. **LangChain Prompt + `ChatGroq` (`app/prompts/rag_prompts.py`, `app/backend/services/rag_service.py`):**
   - Pipeline: `build_rag_prompt() | ChatGroq | StrOutputParser()`
   - Cached per `(api_key, model_name)` on `RAGService` so Streamlit reruns do not recreate LLM clients needlessly.
   - `ChatGroq` initialized with `temperature=0.1`, `max_tokens=1024`, `timeout=20.0`, and `max_retries=0` (disabling nested SDK retries).
   - Untrusted PDF chunks sit inside `<RETRIEVED_CONTEXT>` tags with prompt-injection guards.
7. **Deterministic Citation Synthesis:** `_build_citations()` constructs `[Source N]` records strictly from retrieved chunk metadata (`source_document`, `page_number`, `official_source_url`, `excerpt`)—Groq never invents URLs or page numbers.
8. **Interactive FAQ Chips (`app/frontend/app_pages/ask_assistant.py`):** 10 verified prompts (6 visible by default + `"Show more"`) send genuine HTTP requests to `/chat/ask`, executing live FAISS retrieval + `ChatGroq` synthesis (never pre-written answers).

## 3. Typed Error Handling, Bounded Retry & Fallback

`RAGService` runs at most 2 retries (`MAX_TRANSIENT_RETRIES = 2`) with capped exponential backoff (`<= 3s`, honoring `Retry-After` headers) **only** for transient errors (`429 RateLimitError`, `5xx InternalServerError`, `APITimeoutError`, `APIConnectionError`). Non-retryable client/config errors fail immediately without wasting quota:
- `401 / 403` -> `groq_auth_error`
- `404` -> `groq_model_not_found`
- `400` -> `groq_bad_request`
- `413` -> `groq_payload_too_large`
- `429` -> `groq_rate_limit`
- Timeout -> `groq_timeout`
- Network / `5xx` -> `groq_upstream_error`
- Missing `GROQ_API_KEY` -> `groq_not_configured`

In **every** fallback state, retrieved `citations` and `retrieved_chunks` are preserved with `llm_used=False`, so users still inspect official PDF passages and links.

## 4. Quantitative Retrieval Evaluation

Evaluated via `scripts/evaluate_retrieval.py` on `tests/eval_dataset.json` (10 queries: 9 English, 1 Hindi, `top_k=5`):
- **Hit@5:** **`10/10` (`1.0`)**
- **Mean Reciprocal Rank (MRR):** **`0.85`**
*(Note: Hit@5 measures vector retrieval on the 10-query benchmark set, not end-to-end LLM answer correctness.)*
