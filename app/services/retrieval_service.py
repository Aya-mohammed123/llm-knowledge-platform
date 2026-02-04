from typing import Dict, Any, List

from app.services.hybrid_search_service import hybrid_search_document


def retrieve_chunks_for_rag(
    stored_filename: str,
    query: str,
    top_k: int = 5,
    dim: int = 1024,
    alpha: float = 0.6,
    faiss_k: int = 20,
    bm25_k: int = 20,
) -> Dict[str, Any]:
    result = hybrid_search_document(
        stored_filename=stored_filename,
        query=query,
        top_k=top_k,
        dim=dim,
        alpha=alpha,
        faiss_k=faiss_k,
        bm25_k=bm25_k,
    )

    # keep only what RAG needs
    chunks: List[Dict[str, Any]] = []
    for r in result["results"]:
        chunks.append(
            {
                "chunk_id": r["chunk_id"],
                "chunk_index": r["chunk_index"],
                "start_char": r["start_char"],
                "end_char": r["end_char"],
                "score": r["score_final"],
                "text": r["text"],
            }
        )

    return {
        "stored_filename": stored_filename,
        "query": query,
        "top_k": top_k,
        "alpha": alpha,
        "chunks": chunks,
    }
