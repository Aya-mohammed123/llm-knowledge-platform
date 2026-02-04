from typing import Any, Dict, List
import json

from app.config import settings
from app.core.llm.embedder import Embedder
from app.core.vectorstore.faiss_store import FaissVectorStore
from app.core.vectorstore.bm25_store import BM25Store


def _minmax_norm(scores: Dict[int, float]) -> Dict[int, float]:
    if not scores:
        return {}
    vals = list(scores.values())
    mn, mx = min(vals), max(vals)
    if mx - mn < 1e-12:
        return {k: 1.0 for k in scores}  # all same
    return {k: (v - mn) / (mx - mn) for k, v in scores.items()}


def hybrid_search_document(
    stored_filename: str,
    query: str,
    top_k: int = 5,
    dim: int = 1024,
    alpha: float = 0.6,
    faiss_k: int = 20,
    bm25_k: int = 20,
) -> Dict[str, Any]:
    # paths
    doc_store_dir = settings.vector_dir / stored_filename
    faiss_index_path = doc_store_dir / "index.faiss"
    faiss_meta_path = doc_store_dir / "meta.json"

    bm25_corpus_path = doc_store_dir / "bm25_corpus.json"
    bm25_meta_path = doc_store_dir / "bm25_meta.json"

    if not faiss_index_path.exists() or not faiss_meta_path.exists():
        raise FileNotFoundError("FAISS index not found. Run /documents/{file}/index first.")

    if not bm25_corpus_path.exists() or not bm25_meta_path.exists():
        raise FileNotFoundError("BM25 index not found. Run /documents/{file}/bm25-index first.")

    # load chunks for full text
    doc_path = settings.docs_dir / stored_filename
    chunks_path = doc_path.with_suffix(doc_path.suffix + ".chunks.json")
    if not chunks_path.exists():
        raise FileNotFoundError("Chunks file not found. Run /chunk first.")

    chunks_payload = json.loads(chunks_path.read_text(encoding="utf-8"))
    chunks_list: List[Dict[str, Any]] = chunks_payload["chunks"]

    # ---- FAISS part ----
    embedder = Embedder(dim=dim)
    q_vec = embedder.embed_texts([query])[0]

    faiss_store = FaissVectorStore.load(dim=dim, index_path=faiss_index_path, meta_path=faiss_meta_path)
    faiss_results = faiss_store.search(q_vec, top_k=faiss_k)

    faiss_scores: Dict[int, float] = {}
    for r in faiss_results:
        idx = r.metadata["chunk_index"]
        faiss_scores[idx] = max(faiss_scores.get(idx, float("-inf")), r.score)

    faiss_norm = _minmax_norm(faiss_scores)

    # ---- BM25 part ----
    bm25_store = BM25Store.load(bm25_corpus_path, bm25_meta_path)
    bm25_results = bm25_store.search(query, top_k=bm25_k)

    bm25_scores: Dict[int, float] = {}
    for r in bm25_results:
        idx = r.metadata["chunk_index"]
        bm25_scores[idx] = max(bm25_scores.get(idx, float("-inf")), r.score)

    bm25_norm = _minmax_norm(bm25_scores)

    # ---- merge ----
    all_idxs = set(faiss_norm.keys()) | set(bm25_norm.keys())

    merged = []
    for idx in all_idxs:
        f = faiss_norm.get(idx, 0.0)
        b = bm25_norm.get(idx, 0.0)
        final = alpha * f + (1.0 - alpha) * b

        chunk = chunks_list[idx]
        merged.append({
            "chunk_index": idx,
            "chunk_id": chunk["chunk_id"],
            "stored_filename": stored_filename,
            "start_char": chunk["start_char"],
            "end_char": chunk["end_char"],
            "score_final": final,
            "score_faiss": f,
            "score_bm25": b,
            "text": chunk["text"],
        })

    merged.sort(key=lambda x: x["score_final"], reverse=True)
    merged = merged[:top_k]

    return {
        "stored_filename": stored_filename,
        "query": query,
        "top_k": top_k,
        "alpha": alpha,
        "results": merged,
    }
