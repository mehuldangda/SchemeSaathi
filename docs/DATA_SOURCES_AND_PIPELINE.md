# Official Data Sources & Ingestion Pipeline

Data accuracy in SchemeSaathi relies on using official government PDF circulars, guidelines, and FAQs rather than unofficial blogs.

## 1. Authoritative Portals
- National Scholarship Portal: `https://scholarships.gov.in/`
- Government of India myScheme: `https://www.myscheme.gov.in/`
- Rajasthan Higher & Technical Education: `https://hte.rajasthan.gov.in/`
- Rajasthan Social Justice & Empowerment Department: `https://sje.rajasthan.gov.in/`

## 2. Active Corpus & Scanned-PDF Audit
- **Active Corpus:** **19 verified active schemes** (**16 Central**, **3 Rajasthan**) supported by **33 text-extractable official PDFs** (`data/raw_documents/`) and registered in `data/metadata/schemes_manifest.json`.
- **Archived Exclusions (`data/metadata/excluded_schemes_audit.json`):** 3 Rajasthan SJE schemes (`raj-ambedkar-dbt-voucher`, `raj-mukhyamantri-anuprati-coaching`, `raj-palanhar-yojana`) and 1 scanned FAQ (`central_nmmss_faq.pdf`) relied on image-only scanned PDFs returning 0 extractable characters via PyMuPDF and were archived in `data/archived_documents/`.

## 3. PDF-to-SQLite & FAISS Flow
1. `build_manifest.py` validates scheme metadata and structured eligibility rules with Pydantic, writing `data/metadata/schemes_manifest.json`.
2. `seed.py` populates `schemes` and `source_documents` tables inside `data/processed/schemesaathi.db`.
3. `pdf_extractor.py` extracts PDF text page-by-page using PyMuPDF while keeping 1-based `page_number` and flagging empty/scanned pages.
4. `cleaner.py` and `chunking.py` normalize whitespace and split each page independently with LangChain `RecursiveCharacterTextSplitter` (`chunk_size=800`, `chunk_overlap=150`).
5. `build_vector_index.py` generates **1,434** normalized 384-d embeddings with Sentence Transformers and writes `data/vector_store/index.faiss` and `chunks_metadata.json`.
