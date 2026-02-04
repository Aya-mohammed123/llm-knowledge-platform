# app/core/agents/tools/search_tool.py
from __future__ import annotations

from typing import Any, Dict, List

from app.services.retrieval_service import retrieve_chunks_for_rag


class SearchTool:
    async def __call__(self, args: Dict[str, Any]) -> Dict[str, Any]:
        stored_filename: str = str(args["stored_filename"])
        query: str = str(args["query"])

        top_k: int = int(args.get("top_k", 6))
        dim: int = int(args.get("dim", 1024))
        alpha: float = float(args.get("alpha", 0.6))
        faiss_k: int = int(args.get("faiss_k", 20))
        bm25_k: int = int(args.get("bm25_k", 20))

        result = retrieve_chunks_for_rag(
            stored_filename=stored_filename,
            query=query,
            top_k=top_k,
            dim=dim,
            alpha=alpha,
            faiss_k=faiss_k,
            bm25_k=bm25_k,
        )

        chunks = result.get("chunks", []) if isinstance(result, dict) else []

        # Ensure everything is JSON-serializable (dicts)
        normalized_chunks: List[Dict[str, Any]] = []
        for c in chunks:
            if hasattr(c, "model_dump"):  # pydantic v2
                normalized_chunks.append(c.model_dump())
            elif hasattr(c, "dict"):  # pydantic v1 fallback
                normalized_chunks.append(c.dict())
            elif isinstance(c, dict):
                normalized_chunks.append(c)
            else:
                # last resort: try to coerce
                normalized_chunks.append(dict(c))

        return {"chunks": normalized_chunks}
