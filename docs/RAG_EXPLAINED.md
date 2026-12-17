# RAG Pipeline & Groq Integration Explained

## 1. Why RAG + Groq?
General LLMs rely on static training weights and often misquote income limits or scholarship amounts across government circulars. SchemeSaathi pairs **FAISS vector retrieval** over verified PDFs with **Groq API (`ChatGroq`)** inference:
- **Local Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d):** Generates normalized chunk and query vectors locally offline without embedding API costs. Groq generates only chat completions, not embeddings.
- **Groq (`openai/gpt-oss-120b`):** Integrated via `langchain-groq` (`ChatGroq`), selected as an active production Groq model (`131,072`-token context window, fast inference) and configurable via `GROQ_MODEL` in `.env`.

## 2. Step-by-Step Pipeline
1. **PDF Extraction & Page-Isolated Chunking:** PyMuPDF reads 33 verified PDFs page-by-page (`1`-based `page_number`), cleaner normalizes whitespace, and LangChain `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`) chunks each page independently -> **1,434 searchable chunks**.
2. **FAISS Retrieval:** `RetrievalService.search()` encodes the English question into a normalized `384`-d vector, searches `faiss.IndexFlatIP`, applies optional `scheme_id` / `government_level` filtering, and enforces `min_score=0.15`.
3. **Evidence Gate:** `RAGService` checks `chunks[0].score >= 0.25` (`MIN_EVIDENCE_SCORE`); low-relevance queries stop with `insufficient_evidence` without calling Groq.
4. **Prompt & Groq Generation:** `build_rag_prompt()` passes retrieved text inside `<RETRIEVED_CONTEXT>` tags (prompt-injection defense) and instructs `ChatGroq` (`prompt | llm | StrOutputParser()`) to respond strictly in clear English using only retrieved facts.
5. **Deterministic Citations & Fallbacks:** `_build_citations()` builds `[Source N]` entries directly from retrieved chunk metadata (`source_document`, `page_number`, `official_source_url`, `excerpt`). If `GROQ_API_KEY` is missing or Groq returns `429`/`401`/`404`/`400`/`413`/timeout/`5xx`, retrieved PDF citations are preserved with `llm_used=False`.

## 3. English Retrieval Benchmark
Evaluated via `scripts/evaluate_retrieval.py` on the **9 English queries** in `tests/eval_dataset.json` (`top_k=5`):
- **Hit@5:** **9/9 (`1.0`)**
- **MRR:** **`0.9167`**
*(Hit@5 measures vector retrieval on those 9 test queries, not overall LLM answer accuracy.)*
