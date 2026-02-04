from pathlib import Path
from typing import Any, Dict, List
import json

from app.config import settings
from app.core.llm.embedder import Embedder
from app.core.vectorstore.faiss_store import FaissVectorStore


def search_document(
    stored_filename: str,
    query: str,
    top_k: int = 5,
    dim: int = 1024,
) -> Dict[str, Any]:
    doc_store_dir = settings.vector_dir / stored_filename
    index_path = doc_store_dir / "index.faiss"
    meta_path = doc_store_dir / "meta.json"

    if not index_path.exists() or not meta_path.exists():
        raise FileNotFoundError("Index not found. Run /index first.")

    # load chunks so we can return full text
    doc_path = settings.docs_dir / stored_filename
    chunks_path = doc_path.with_suffix(doc_path.suffix + ".chunks.json")
    if not chunks_path.exists():
        raise FileNotFoundError("Chunks file not found. Run /chunk first.")

    chunks_payload = json.loads(chunks_path.read_text(encoding="utf-8"))
    chunks_list: List[Dict[str, Any]] = chunks_payload["chunks"]

    # load store
    store = FaissVectorStore.load(dim=dim, index_path=index_path, meta_path=meta_path)

    # embed query
    embedder = Embedder(dim=dim)
    q_vec = embedder.embed_texts([query])

    # search
    results = store.search(q_vec[0], top_k=top_k)

    # attach full text by chunk_index
    enriched = []
    for r in results:
        idx = r.metadata["chunk_index"]
        full_text = chunks_list[idx]["text"] if 0 <= idx < len(chunks_list) else ""
        enriched.append({
            "score": r.score,
            **r.metadata,
            "text": full_text,
        })

    return {
        "stored_filename": stored_filename,
        "query": query,
        "top_k": top_k,
        "results": enriched,
    }
