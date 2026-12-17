"""Evaluate semantic retrieval Recall@K against tests/eval_dataset.json."""

from __future__ import annotations

import json

from app.backend.config import PROJECT_ROOT
from app.backend.services.retrieval_service import RetrievalService


def evaluate_retrieval(top_k: int = 5) -> dict:
    eval_path = PROJECT_ROOT / "tests" / "eval_dataset.json"
    dataset = json.loads(eval_path.read_text(encoding="utf-8"))

    retriever = RetrievalService()
    if not retriever.load():
        raise RuntimeError("FAISS vector store not found. Run `python -m app.ingestion.build_vector_index` first.")

    hits = 0
    mrr_sum = 0.0
    details = []

    for item in dataset:
        chunks = retriever.search(item["question"], top_k=top_k, min_score=0.0)
        retrieved_ids = [c.scheme_id for c in chunks]
        expected = set(item["expected_scheme_ids"])
        hit = any(sid in expected for sid in retrieved_ids)
        rank = next((idx + 1 for idx, sid in enumerate(retrieved_ids) if sid in expected), None)
        if hit:
            hits += 1
        if rank is not None:
            mrr_sum += 1.0 / rank
        details.append(
            {
                "id": item["id"],
                "language": item["language"],
                "hit_at_k": hit,
                "first_relevant_rank": rank,
                "top_retrieved": retrieved_ids[:3],
                "top_score": chunks[0].score if chunks else None,
            }
        )

    total = len(dataset)
    return {
        "top_k": top_k,
        "total_queries": total,
        "hits": hits,
        "hit_rate": round(hits / total, 4) if total else 0.0,
        "mrr": round(mrr_sum / total, 4) if total else 0.0,
        "details": details,
    }


if __name__ == "__main__":
    report = evaluate_retrieval(top_k=5)
    print(json.dumps(report, indent=2, ensure_ascii=False))
