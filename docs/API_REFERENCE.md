# SchemeSaathi REST API Reference

Base URL (local): `http://127.0.0.1:8000`
Swagger / OpenAPI Docs: `GET /docs`
Postman Collection: [docs/SchemeSaathi.postman_collection.json](SchemeSaathi.postman_collection.json)

---

## Endpoints Summary (9 Endpoints)

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Backend readiness, loaded schemes (`19`), FAISS chunks (`1434`), Groq config status |
| `GET` | `/schemes` | List/filter schemes (`government_level`, `state`, `category`, `search`) |
| `GET` | `/schemes/{scheme_id}` | Full details, rules, document checklist, provenance |
| `POST` | `/eligibility/evaluate` | Evaluate `UserProfile` deterministically across all/filtered schemes |
| `POST` | `/eligibility/discover` | Categorized Discovery-First classification + missing fields per scheme |
| `POST` | `/eligibility/check/{scheme_id}` | Single-scheme check returning unresolved `FollowUpFieldSpec` questions |
| `POST` | `/schemes/compare` | Compare 2 to 4 verified schemes side-by-side |
| `GET` | `/retrieval/search` | Direct semantic vector search over FAISS index |
| `POST` | `/chat/ask` | Grounded RAG Q&A (`ChatGroq`) returning answer, latency, citations, typed errors |

---

## Key Endpoint Schemas

### 1. `GET /health`
```json
{
  "status": "ok",
  "service": "SchemeSaathi API",
  "schemes_loaded": 19,
  "vector_store_ready": true,
  "indexed_chunks": 1434,
  "groq_configured": true,
  "groq_model": "openai/gpt-oss-120b",
  "embedding_model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
}
```

### 2. `POST /eligibility/discover`
Request (`DiscoveryRequest`):
```json
{
  "profile": { "state": "Rajasthan" },
  "central_only": false
}
```
Response (`DiscoveryResponse`): Returns counts and categorized lists (`matches`, `may_apply`, `not_eligible`, `unable_to_assess`), each carrying `missing_fields` and `missing_field_specs` (`FollowUpFieldSpec`) for follow-up UI generation.

### 3. `POST /eligibility/check/{scheme_id}`
Request (`SchemeCheckRequest`): `{"profile": { ... }}`  
Response (`SchemeCheckResponse`): Returns `discovery_bucket`, full `eligibility_result` (`PASS`/`FAIL`/`UNKNOWN`), `missing_fields`, `missing_field_specs`, and `limitations_or_notes`. Returns `404` for unknown `scheme_id`.

### 4. `POST /chat/ask`
Request (`ChatAskRequest`): `{"question": "...", "scheme_id": null, "government_level": null, "top_k": 5, "history": []}`  
Response (`ChatAskResponse`): Returns `answer`, `llm_used`, typed `llm_status` (`generated`, `groq_not_configured`, `groq_rate_limit`, `groq_auth_error`, `groq_model_not_found`, `groq_bad_request`, `groq_payload_too_large`, `groq_timeout`, `groq_upstream_error`, `insufficient_evidence`), `model_name`, `error_code`, `latency_ms`, `citations`, `retrieved_chunks`, and `notice`.
