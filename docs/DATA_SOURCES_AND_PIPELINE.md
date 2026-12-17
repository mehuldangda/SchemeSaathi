# Official Data Sources & Ingestion Pipeline

Data accuracy in SchemeSaathi relies on using official government-published PDF guidelines, circulars, and FAQs rather than coaching portals or secondary blogs.

## 1. Authoritative Portals

- **National Scholarship Portal (NSP):** `https://scholarships.gov.in/` and `https://scholarships.gov.in/All-Scholarships`
- **Government of India myScheme (discovery):** `https://www.myscheme.gov.in/`
- **Rajasthan Higher & Technical Education (HTE):** `https://hte.rajasthan.gov.in/`
- **Rajasthan Social Justice & Empowerment Department (SJE):** `https://sje.rajasthan.gov.in/`

## 2. Data Audit & Scanned-PDF Policy

During final curation, all candidate documents were audited for extractability using PyMuPDF (`import pymupdf`) without introducing fragile OCR dependencies:

- **Active Corpus:** **19 verified active schemes** (**16 Central**, **3 Rajasthan**) supported by **33 official text-extractable PDFs** stored in `data/raw_documents/` (~39.5 MB) and registered in `data/metadata/schemes_manifest.json`.
- **Audit & Exclusions (`data/metadata/excluded_schemes_audit.json`):**
  - **3 Rajasthan State schemes excluded & archived** in `data/archived_documents/` because their official SJE circulars are image-only scanned PDFs returning 0 extractable characters via PyMuPDF (or navigation-only ASP.NET links without inline rules):
    1. `raj-ambedkar-dbt-voucher` (`partially_verified`) — 2021 scanned guidelines PDF + 2024 SSO UI login manual lacking category income limits.
    2. `raj-mukhyamantri-anuprati-coaching` (`unverified`) — 11-page image-only scanned circular + navigation-only SJE HTML pages.
    3. `raj-palanhar-yojana` (`unverified`) — 3-page image-only scanned revision order + navigation-only SJE HTML page.
  - **1 scanned supplement excluded from an active scheme:** `doc_nmmss_f` (`central_nmmss_faq.pdf`, 10-page scanned PDF). `central-nmmss` remains active and verified through `central_nmmss_guidelines.pdf` (8 extracted pages, 26 indexed chunks).
- **BeautifulSoup Removal Decision:** Auditing confirmed that 100% of verified active scheme text comes directly from official PDFs (the few HTML files belonged strictly to excluded Rajasthan pages). `html_extractor.py`, `beautifulsoup4`, and `lxml` were therefore removed from the ingestion pipeline to simplify dependencies and preserve clean PDF page-number citations. Official application/portal URLs remain preserved in structured SQLite metadata.

## 3. Active Verified Schemes (19 Total)

### Central Government Schemes (16)
1. `central-pm-usp-csss` — PM-USP Central Sector Scheme of Scholarship for College and University Students (CSSS)
2. `central-nmmss` — National Means-cum-Merit Scholarship Scheme (NMMSS)
3. `central-aicte-pragati-degree` — AICTE Pragati Scholarship Scheme for Girl Students (Technical Degree)
4. `central-aicte-pragati-diploma` — AICTE Pragati Scholarship Scheme for Girl Students (Technical Diploma)
5. `central-aicte-saksham-degree` — AICTE Saksham Scholarship Scheme for Specially-Abled Students (Degree)
6. `central-aicte-saksham-diploma` — AICTE Saksham Scholarship Scheme for Specially-Abled Students (Diploma)
7. `central-aicte-swanath-degree` — AICTE Swanath Scholarship Scheme (Technical Degree)
8. `central-aicte-swanath-diploma` — AICTE Swanath Scholarship Scheme (Technical Diploma)
9. `central-ugc-pg-scholarship` — UGC National Scholarship for Post Graduate Studies (NSP-PG)
10. `central-top-class-sc` — Central Sector Scholarship of Top Class Education for SC Students
11. `central-pm-yasasvi-school-obc` — PM-YASASVI Top Class Education in Schools for OBC, EBC and DNT Students
12. `central-pm-yasasvi-college-obc` — PM-YASASVI Top Class Education in College for OBC, EBC and DNT Students
13. `central-free-coaching-sc-obc-pmcares` — Free Coaching Scheme for SC, OBC and PM CARES Children
14. `central-tribal-top-class-st` — National Fellowship & Scholarship for Higher Education of ST Students (Top Class)
15. `central-depd-pwd-postmatric` — Post-Matric Scholarship for Students with Disabilities (DEPwD)
16. `central-labour-beedi-cine-postmatric` — Financial Assistance for Education to Wards of Beedi / Cine / IOMC / LSDM Workers (Post-Matric)

### Rajasthan State Schemes (3)
17. `raj-swami-vivekananda-scholarship` — Swami Vivekananda Scholarship for Academic Excellence (SVS)
18. `raj-pms-obc-ebc-dnt` — Post-Matric Scholarship for OBC, EBC and DNT Students (Rajasthan)
19. `raj-pms-st` — Post-Matric Scholarship for Scheduled Tribe (ST) Students (Rajasthan)

## 4. Pipeline Flow: Raw PDF -> SQLite & FAISS

1. **Manifest Validation (`app/ingestion/build_manifest.py`)**: Validates every scheme and rule structure with Pydantic `SchemeDetail`, writing `data/metadata/schemes_manifest.json`.
2. **SQLite Seeding (`app/backend/database/seed.py`)**: Populates `schemes` and `source_documents` inside `data/processed/schemesaathi.db` (`reset=True` ensures excluded schemes are purged).
3. **PDF Page Extraction (`app/ingestion/extractors/pdf_extractor.py`)**: Iterates page-by-page with PyMuPDF, logs any empty/scanned pages (`< 20` cleaned chars), extracts candidate headings, and cleans text (`app/ingestion/cleaner.py`, NFKC normalization preserving Devanagari and `₹` symbols).
4. **Page-Preserving Chunking (`app/ingestion/chunking.py`)**: Splits each page independently (`chunk_size=800`, `chunk_overlap=150`) so `page_number` never crosses pages.
5. **Embedding & Vector Indexing (`app/ingestion/build_vector_index.py`)**: Encodes **1,434 chunks** into 384-dimensional L2-normalized vectors via `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` and persists `index.faiss`, `chunks_metadata.json`, and `index_manifest.json`.
