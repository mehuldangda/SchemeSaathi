# RAG Pipeline Explained

## 1. What is Retrieval-Augmented Generation (RAG)?
Large Language Models (LLMs) like Gemini have general knowledge from training data, which may be outdated or inaccurate for specific Indian government circulars. **RAG** solves this by retrieving relevant passages from verified official documents at query time and instructing the LLM to answer strictly from those passages.

## 2. Why RAG is Used in SchemeSaathi
- **Grounded Accuracy**: Scheme guidelines change across academic years (e.g., CSSS 2022–23 onwards, DEPwD Sept 2024 revision, AICTE Swanath May 2025).
- **Verifiable Citations**: Every answer links back to the exact downloaded PDF/HTML document and page number or section.
- **No Hallucinated Thresholds**: If retrieved evidence has low similarity (`score < 0.25`), `RAGService` refuses to call the LLM and informs the user honestly.

## 3. End-to-End Pipeline Implementation

### Step A: Official Document Extraction
- **PDFs (`app/ingestion/extractors/pdf_extractor.py`)**: Uses `PyMuPDF` (`import pymupdf`) to extract text **page by page**. Empty/scanned PDFs (such as SJE Rajasthan's 2021 scanned circulars) are detected cleanly (`empty_or_scanned_pages`) rather than silently pretending extraction succeeded.
- **HTML (`app/ingestion/extractors/html_extractor.py`)**: Uses `BeautifulSoup` (`lxml`) to strip `<script>`, `<style>`, `<nav>`, `<header>`, and `<footer>`, splitting content by headings (`h1`–`h4`) with `page_number=None` so webpage citations never invent page numbers.

### Step B: Cleaning and Page-Preserving Chunking
- `clean_extracted_text` (`app/ingestion/cleaner.py`) applies NFKC Unicode normalization while preserving Devanagari (Hindi) script, rupee symbols, and numbers.
- `chunk_segments` (`app/ingestion/chunking.py`) runs LangChain's `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) **within each page/section independently**. This guarantees `page_number` never blurs across pages.
- Every chunk retains: `chunk_id`, `scheme_id`, `scheme_name`, `government_level`, `source_document`, `source_type`, `official_source_url`, `page_number`, `section`, `department`, `state`, and `document_date`.

### Step C: Multilingual Embeddings & FAISS Indexing
- `EmbeddingModel` (`app/ingestion/embeddings.py`) uses `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dimensions) to support both English and Hindi queries.
- Embeddings are L2-normalized (`normalize_embeddings=True`), so inner product (`faiss.IndexFlatIP`) equals exact cosine similarity.
- `build_vector_index.py` saves `data/vector_store/index.faiss` and `data/vector_store/chunks_metadata.json`.

### Step D: Metadata-Filtered Retrieval
- `RetrievalService.search` (`app/backend/services/retrieval_service.py`) encodes the user's question and searches FAISS.
- When `scheme_id` or `government_level` filters are active, it retrieves a wider candidate pool (`max(top_k * 10, 50)`), filters by metadata, and returns up to `top_k` chunks above `min_score`.

### Step E: Context Construction, Gemini Generation & Citations
- `app/prompts/rag_prompts.py` builds a LangChain `ChatPromptTemplate` whose system prompt:
  - Restricts answers strictly to `<RETRIEVED_CONTEXT>`.
  - Treats retrieved text as untrusted reference data (prompt-injection defense).
  - Supports English and Hindi responses matching the user's language.
  - Forbids making binding eligibility approvals or inventing URLs/page numbers.
- `RAGService.ask` (`app/backend/services/rag_service.py`) invokes `prompt | llm | StrOutputParser()` using `ChatGoogleGenerativeAI` (`GEMINI_MODEL` from `.env`).
- Citations are built deterministically in `_build_citations()` from retrieved chunk metadata—never generated freehand by the LLM.

## 4. Limitations & Alternatives
- **Scanned PDFs**: PyMuPDF extracts embedded text only; image-only PDFs require OCR (e.g., Tesseract) in future work.
- **Dense-Only Search**: Exact scheme codes or numbers sometimes benefit from hybrid BM25 + FAISS retrieval.
- **Alternatives**: ChromaDB or Qdrant could replace local FAISS if distributed multi-node filtering is needed later.
