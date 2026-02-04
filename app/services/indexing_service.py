from pathlib import Path
import json
from typing import Dict, Any, List

from app.config import settings
from app.core.llm.embedder import Embedder
from app.core.vectorstore.faiss_store import FaissVectorStore


def build_index_for_document(stored_filename: str, dim: int = 1024) -> Dict[str, Any]:
    doc_path = settings.docs_dir / stored_filename
    chunks_path = doc_path.with_suffix(doc_path.suffix + ".chunks.json")

    if not chunks_path.exists():
        raise FileNotFoundError("Chunks file not found. Run /chunk first.")

    payload = json.loads(chunks_path.read_text(encoding="utf-8"))
    chunks: List[Dict[str, Any]] = payload["chunks"]

    texts = [c["text"] for c in chunks]

    embedder = Embedder(dim=dim)
    vectors = embedder.embed_texts(texts)

    # build metadata aligned with vectors order
    metadata = []
    for c in chunks:
        metadata.append({
            "chunk_id": c["chunk_id"],
            "stored_filename": stored_filename,
            "chunk_index": c["chunk_index"],
            "start_char": c["start_char"],
            "end_char": c["end_char"],
            "text_preview": c["text"][:200],
        })

    store = FaissVectorStore(dim=dim)
    store.add(vectors, metadata)

    # persist
    doc_store_dir = settings.vector_dir / stored_filename
    index_path = doc_store_dir / "index.faiss"
    meta_path = doc_store_dir / "meta.json"
    store.save(index_path, meta_path)

    return {
        "message": "indexed",
        "stored_filename": stored_filename,
        "num_vectors": len(metadata),
        "dim": dim,
        "index_path": str(index_path),
        "meta_path": str(meta_path),
    }
