from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple
import json
import numpy as np
import faiss


@dataclass
class SearchResult:
    score: float
    metadata: Dict[str, Any]


class FaissVectorStore:
    """
    FAISS IndexFlatIP for cosine similarity (because we normalize vectors).
    """

    def __init__(self, dim: int):
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)  # inner product
        self.metadata: List[Dict[str, Any]] = []

    def add(self, vectors: np.ndarray, metadata: List[Dict[str, Any]]) -> None:
        if vectors.dtype != np.float32:
            vectors = vectors.astype(np.float32)

        if vectors.ndim != 2 or vectors.shape[1] != self.dim:
            raise ValueError(f"vectors must be shape (N, {self.dim})")

        if len(metadata) != vectors.shape[0]:
            raise ValueError("metadata length must match vectors count")

        self.index.add(vectors)
        self.metadata.extend(metadata)

    def search(self, query_vector: np.ndarray, top_k: int = 5) -> List[SearchResult]:
        if query_vector.dtype != np.float32:
            query_vector = query_vector.astype(np.float32)
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)

        scores, idxs = self.index.search(query_vector, top_k)

        results: List[SearchResult] = []
        for score, i in zip(scores[0], idxs[0]):
            if i == -1:
                continue
            results.append(SearchResult(score=float(score), metadata=self.metadata[i]))
        return results

    def save(self, index_path: Path, meta_path: Path) -> None:
        index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(index_path))
        meta_path.write_text(json.dumps(self.metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, dim: int, index_path: Path, meta_path: Path) -> "FaissVectorStore":
        store = cls(dim)
        store.index = faiss.read_index(str(index_path))
        store.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        return store
