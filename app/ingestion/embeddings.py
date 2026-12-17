"""Sentence Transformers embedding wrapper for multilingual English/Hindi retrieval."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Iterable

# Prevent hf-xet stalls on Windows during HuggingFace Hub downloads
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import numpy as np
from sentence_transformers import SentenceTransformer

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class EmbeddingModel:
    """Lazy-loading wrapper around SentenceTransformer producing normalized float32 vectors."""

    def __init__(self, model_name: str = DEFAULT_EMBEDDING_MODEL) -> None:
        self.model_name = model_name
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            try:
                self._model = SentenceTransformer(self.model_name, local_files_only=True)
            except Exception:
                self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_texts(self, texts: Iterable[str], batch_size: int = 32) -> np.ndarray:
        """Encode a sequence of texts into L2-normalized float32 embeddings."""
        text_list = list(texts)
        if not text_list:
            return np.empty((0, 0), dtype=np.float32)
        vectors = self.model.encode(
            text_list,
            batch_size=batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return np.asarray(vectors, dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Encode a single query string into shape (1, dim) normalized float32 array."""
        return self.embed_texts([query], batch_size=1)


@lru_cache(maxsize=2)
def get_embedding_model(model_name: str = DEFAULT_EMBEDDING_MODEL) -> EmbeddingModel:
    """Return cached EmbeddingModel instance."""
    return EmbeddingModel(model_name=model_name)
