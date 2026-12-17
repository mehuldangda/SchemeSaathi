# SchemeSaathi REST API Reference

Base URL (local development): `http://127.0.0.1:8000`
Interactive OpenAPI / Swagger Docs: `GET /docs`
Postman Collection: [docs/SchemeSaathi.postman_collection.json](SchemeSaathi.postman_collection.json)

---

## Endpoints Overview

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Backend readiness, loaded scheme count, FAISS chunk count, Gemini config status |
| `GET` | `/schemes` | List active schemes with optional filtering (`government_level`, `state`, `category`, `search`) |
| `GET` | `/schemes/{scheme_id}` | Full scheme details, structured rules, document checklist, provenance |
| `POST` | `/eligibility/evaluate` | Evaluate a `UserProfile` deterministically against all/selected schemes |
| `POST` | `/schemes/compare` | Compare 2 to 4 verified schemes side by side |
| `GET` | `/retrieval/search` | Direct semantic vector search over indexed official PDFs |
| `POST` | `/chat/ask` | Grounded RAG Q&A (`Ask SchemeSaathi`) returning answer + citations |

---

## 1. `GET /health`

Returns application health and configuration readiness (without exposing secrets).

**Example Response (`200 OK`)**
```json
{
  "status": "ok",
  "schemes_loaded": 19,
  "vector_store_ready": true,
  "indexed_chunks": 1434,
  "gemini_configured": true,
  "gemini_model": "gemini-3.5-flash-lite"
}
```

## 2. `GET /schemes`

**Query Parameters (all optional):**
- `government_level`: `"Central"` | `"State"`
- `state`: State name (`"Rajasthan"` returns both Rajasthan state schemes and `"All India"` Central schemes)
- `category`: Partial/exact category match
- `search`: Substring search across name, department, purpose, overview

Returns `list[SchemeSummary]`.

## 3. `GET /schemes/{scheme_id}`

Returns `SchemeDetail` including `overview`, `eligibility_summary`, `application_steps`, `documents_checklist`, `eligibility_rules`, `source_documents`, and `limitations_or_notes`. Returns `404` if `scheme_id` is not found.

## 4. `POST /eligibility/evaluate`

**Request Body (`EligibilityEvaluateRequest`)**
```json
{
  "profile": {
    "age": 20,
    "state": "Rajasthan",
    "annual_family_income": 220000,
    "social_category": "OBC",
    "is_student": true,
    "education_level": "Undergraduate / Technical Degree"
  }
}
```

**Response (`EligibilityEvaluateResponse`, `200 OK`)**
- `total_evaluated`: `int`
- `results`: `list[SchemeEligibilityResult]` ordered cleanly (`Eligible` -> `Potentially eligible` -> `Unable to determine` -> `Not eligible`), each containing `outcome`, `passed_count`, `failed_count`, `unknown_count`, `conditions` (`PASS` / `FAIL` / `UNKNOWN` + `source_reference`), and `summary_reason`.
- `disclaimer`: Informational disclaimer string.

## 5. `POST /schemes/compare`

**Request Body (`SchemeComparisonRequest`)**
`scheme_ids`: 2 to 4 valid `scheme_id` strings (`min_length=2, max_length=4`).

**Response (`SchemeComparisonResponse`, `200 OK`)**
Returns `schemes: list[SchemeDetail]` and `disclaimer`. Returns `404` if any requested ID is missing.

## 6. `GET /retrieval/search`

**Query Parameters:**
- `query` (required, `min_length=2`)
- `top_k` (`1..10`, default `5`)
- `scheme_id` (optional metadata filter)
- `government_level` (`"Central"` | `"State"`, optional)

Returns `list[RetrievedChunk]` with cosine similarity `score`, chunk text, `page_number`, `source_document`, and `official_source_url`. Returns `503` if the FAISS vector index is not built.

## 7. `POST /chat/ask`

**Request Body (`ChatAskRequest`)**
```json
{
  "question": "What is the income limit and scholarship rate under PM-USP CSSS?",
  "scheme_id": "central-pm-usp-csss",
  "top_k": 5,
  "history": []
}
```

**Response (`ChatAskResponse`, `200 OK`)**
- `answer`: Grounded explanation or explicit insufficient-evidence / fallback message
- `llm_used`: `bool`
- `llm_status`: `"generated"` | `"gemini_not_configured"` | `"gemini_quota_or_api_error"` | `"insufficient_evidence"`
- `model_name`: Configured Gemini model when called
- `citations`: `list[Citation]` built strictly from retrieved chunk metadata
- `retrieved_chunks`: `list[RetrievedChunk]`
- `notice`: Optional configuration, quota, or retrieval notice
